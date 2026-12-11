"""The plan as work: issues, stack, variants, and the gate that fails a build.

These are the features that decide whether a plan is read once or lives in a tracker and a pipeline.
They are also the ones easiest to fake, so the tests check the join against the real catalogue and
the real engine rather than fixtures: an issue must carry the area's actual requirement, a stack row
must carry the actual licence, and a variant must be the engine's own answer to different answers.
"""
from __future__ import annotations

import csv
import io
import json
import os
import tempfile
import unittest

from planner import issues as issue_export
from planner import stack as stack_export
from planner.cli import main
from planner.engine import Planner
from planner.review import review
from planner.variants import compare, render_markdown

IDEA = "a marketplace where farmers sell produce to restaurants, with delivery and payments"


class IssueTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.planner = Planner()
        cls.plan = cls.planner.plan(IDEA)
        cls.items = issue_export.issues(cls.plan, cls.planner.areas, plan_id="plan-1")

    def test_one_issue_per_area_in_scope(self):
        self.assertEqual(len(self.items), len(self.plan["required"]))

    def test_an_issue_carries_the_frameworks_own_words(self):
        item = next(entry for entry in self.items if entry["area"] == "P4")
        self.assertIn(self.planner.areas["P4"]["requirement"][:40], item["body"])
        self.assertIn(self.planner.areas["P4"]["evidence"][:40], item["body"])
        self.assertIn("Evidence register item", item["body"])
        self.assertIn("role:A2", item["labels"])

    def test_the_gate_is_named_where_the_framework_names_one(self):
        with_gate = [item for item in self.items if item["gate"]]
        self.assertTrue(with_gate, "no issue was linked to a gate")
        self.assertTrue(all(item["gate"].startswith("G") for item in with_gate))

    def test_csv_is_importable(self):
        rows = list(csv.DictReader(io.StringIO(issue_export.render_csv(self.items))))
        self.assertEqual(len(rows), len(self.items))
        self.assertEqual(set(rows[0]), {"title", "body", "labels", "area", "gate", "role", "role_label"})
        self.assertIn("plan", rows[0]["labels"])

    def test_markdown_groups_by_gate(self):
        text = issue_export.render_markdown(self.items, self.plan)
        self.assertIn("## G", text)
        self.assertEqual(text.count("- [ ]"), len(self.items))

    def test_the_open_questions_can_come_too(self):
        items = issue_export.issues(self.plan, self.planner.areas, include_unknowns=True)
        questions = [item for item in items if "question" in item["labels"]]
        self.assertTrue(questions)
        self.assertLessEqual(len(questions), 10)
        self.assertIn("How to close it", questions[0]["body"])

    def test_a_cell_cannot_run_a_formula_on_open(self):
        hostile = [{"title": "=HYPERLINK(\"http://x\")", "body": "@SUM(1)", "labels": ["plan"],
                    "area": "-A1", "gate": "", "role": "", "role_label": "+cmd"}]
        rows = list(csv.DictReader(io.StringIO(issue_export.render_csv(hostile))))
        for value in rows[0].values():
            self.assertFalse(value.startswith(("=", "+", "@")), value)
        self.assertTrue(rows[0]["title"].startswith("'="))
        self.assertTrue(rows[0]["area"].startswith("'-"))
        self.assertTrue(rows[0]["role_label"].startswith("'+"))
        self.assertEqual(rows[0]["labels"], "plan", "a harmless cell is left alone")

    def test_json_round_trips(self):
        self.assertEqual(json.loads(issue_export.render_json(self.items)), self.items)


class StackTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.planner = Planner()
        cls.plan = cls.planner.plan(IDEA)

    def test_every_role_in_the_plan_gets_a_row(self):
        report = stack_export.recommend(self.plan, self.planner.areas, limit=2)
        self.assertEqual(len(report["roles"]), len(self.plan["roles"]))

    def test_a_repository_is_reported_with_its_licence(self):
        report = stack_export.recommend(self.plan, self.planner.areas, limit=3)
        repos = [repo for role in report["roles"] for repo in role["repositories"]]
        self.assertTrue(repos, "the catalogue contributed nothing")
        for repo in repos:
            self.assertTrue(repo["url"].startswith("https://"))
            self.assertTrue(repo["licence"], "a licence must never be blank")
            self.assertTrue(repo["last_verified"])

    def test_permissive_only_filters_copyleft(self):
        report = stack_export.recommend(self.plan, self.planner.areas, limit=6, permissive_only=True)
        for role in report["roles"]:
            for repo in role["repositories"]:
                self.assertNotIn("GPL", repo["licence"].upper(), repo["name"])

    def test_a_missing_catalogue_is_said_not_faked(self):
        report = stack_export.recommend(self.plan, self.planner.areas, catalogue=None)
        self.assertTrue(report["roles"])
        # Passing None loads the real catalogue; an install without it must return a note, not a crash.
        class Broken:
            rows = []
            def verified_on(self):
                return ""
        empty = stack_export.recommend(self.plan, self.planner.areas, catalogue=Broken())
        self.assertTrue(all(role["repositories"] == [] for role in empty["roles"]))

    def test_markdown_names_the_verification_date(self):
        report = stack_export.recommend(self.plan, self.planner.areas, limit=1)
        text = stack_export.render_markdown(report)
        self.assertIn("verified", text.lower())
        self.assertIn("not an endorsement", text)


class VariantTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.planner = Planner()
        cls.base = cls.planner.plan(IDEA)
        cls.narrow = cls.planner.plan(IDEA, {"markets": "home", "scale": "thousands"})

    def test_identical_answers_are_said_to_change_nothing(self):
        delta = compare(self.base, self.planner.plan(IDEA), self.planner.areas)
        self.assertTrue(delta["identical"])
        self.assertIn("No change", render_markdown([delta]))

    def test_a_variant_says_what_it_defers(self):
        delta = compare(self.base, self.narrow, self.planner.areas, name="home launch")
        self.assertFalse(delta["identical"])
        self.assertTrue(delta["deferred"] or delta["leaving"])
        self.assertTrue(delta["unknowns_resolved"], "answering questions must resolve some")
        text = render_markdown([delta])
        self.assertIn("home launch", text)
        self.assertIn("Deferred", text)

    def test_the_delta_is_reproducible(self):
        first = compare(self.base, self.narrow, self.planner.areas)
        second = compare(self.base, self.planner.plan(IDEA, {"markets": "home", "scale": "thousands"}),
                         self.planner.areas)
        self.assertEqual(first, second)


class GateTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.mkdtemp()
        self.plan_path = os.path.join(self.directory, "plan.json")
        self.assertEqual(main(["plan", IDEA, "--json", self.plan_path, "--quiet"]), 0)
        with open(self.plan_path, encoding="utf-8") as handle:
            self.plan = json.load(handle)

    def _register(self, fully_evidenced: bool) -> str:
        items = {}
        for gate in self.plan["gates"]:
            for row in gate["rows"]:
                key = f"{gate['id']}/{row['required']}"
                items[key] = ({"state": "E", "artefact": "decision record", "url": "https://example.com/x",
                               "date": "2026-12-01", "owner": "PM", "critical": False}
                              if fully_evidenced else
                              {"state": "", "artefact": "", "url": "", "date": "", "owner": "",
                               "critical": False})
        path = os.path.join(self.directory, "register.json")
        with open(path, "w", encoding="utf-8") as handle:
            json.dump({"items": items, "gates": {}, "waivers": []}, handle)
        return path

    def test_an_empty_register_fails_the_build(self):
        code = _quiet(lambda: main(["gate", self.plan_path, "--require", "G0"]))
        self.assertEqual(code, 1, "a blocked gate must fail the build")

    def test_an_evidenced_register_passes(self):
        code = _quiet(lambda: main(["gate", self.plan_path, "--register", self._register(True),
                                    "--require", "G0"]))
        self.assertEqual(code, 0)

    def test_a_gate_that_does_not_exist_is_an_error(self):
        import contextlib
        import io
        with self.assertRaises(SystemExit), contextlib.redirect_stdout(io.StringIO()):
            main(["gate", self.plan_path, "--require", "G9"])

    def test_the_review_agrees_with_the_exit_code(self):
        with open(self._register(True), encoding="utf-8") as handle:
            result = review(self.plan, json.load(handle))
        gate = next(gate for gate in result["gates"] if gate["id"] == "G0")
        self.assertIn(gate["verdict"], ("open", "pass"))

    def test_export_writes_issues_to_a_file(self):
        out = os.path.join(self.directory, "issues.csv")
        self.assertEqual(main(["export", self.plan_path, "--issues", "csv", "--out", out]), 0)
        with open(out, newline="", encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        self.assertGreater(len(rows), 40)
        self.assertIn("body", rows[0])


class _stderr:
    """Swap sys.stderr for a sink, so a test can assert on a message it does not need to read."""

    def __init__(self, sink):
        self.sink = sink

    def __enter__(self):
        import sys
        self.saved = sys.stderr
        sys.stderr = self.sink
        return self

    def __exit__(self, *exc):
        import sys
        sys.stderr = self.saved
        return False


def _quiet(function):
    """Run a CLI command with stdout and stderr swallowed; return its exit code."""
    import contextlib
    import io
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        try:
            return function()
        except SystemExit as exit_code:
            return int(exit_code.code or 0)


if __name__ == "__main__":
    unittest.main()
