"""The planner is only worth trusting if its inputs are self-consistent and its output is checkable.

These tests do not test opinions. They test the invariants that make a plan usable:
every rule points at something real, every area lands in exactly one state, every reason has a
source, and the same idea always plans the same way.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import unittest

from planner.engine import SYNONYMS, FAMILY_BY_NATURE, Planner, words
from planner.render import render, summary

IDEAS = [
    "a marketplace where farmers sell produce to restaurants, with delivery and payments",
    "an internal tool for our support team to manage tickets",
    "a mobile app for tracking my gym workouts",
    "clinical records software for a small clinic",
    "an AI chatbot that answers questions about our documents",
    "a cli that lints terraform",
]


class SpecIntegrity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.planner = Planner()
        cls.data = cls.planner.data
        cls.area_ids = {area["id"] for area in cls.data["areas"]}
        cls.question_ids = {q["id"] for q in cls.data["questions"]}
        cls.archetypes = {a["name"] for a in cls.data["archetypes"]}

    def test_documents_parsed_completely(self):
        self.assertEqual(len(self.data["areas"]), 72)
        self.assertEqual(len(self.data["gates"]), 8)
        self.assertEqual(len(self.data["archetypes"]), 85)
        self.assertEqual(len(self.data["questions"]), 24)

    def test_areas_have_all_nine_fields(self):
        # The nine fields MASTER.md defines: Purpose, Requirement, Options, Depends on, Risks,
        # Owner, Evidence, Acceptance, Lifecycle.
        required = {"purpose", "requirement", "options", "depends", "risks",
                    "owner", "evidence", "acceptance", "lifecycle"}
        for area in self.data["areas"]:
            missing = required - set(area)
            self.assertFalse(missing, f"{area['id']} missing {missing}")
            for field in required:
                self.assertTrue(str(area[field]).strip(), f"{area['id']} has empty {field}")

    def test_every_rule_points_at_a_real_area_and_question(self):
        for rule in self.data["rules"]["rules"]:
            self.assertIn(rule["when"]["q"], self.question_ids)
            for area_id in rule["areas"]:
                self.assertIn(area_id, self.area_ids, f"rule {rule['id']} names unknown area {area_id}")
            self.assertTrue(rule["reason"].strip())
            self.assertTrue(rule["source"].strip(), f"rule {rule['id']} has no source")

    def test_spine_areas_exist(self):
        for area_id in self.data["rules"]["spine"]:
            self.assertIn(area_id, self.area_ids)

    def test_tier_floors_and_gates_reference_real_questions_and_areas(self):
        for _axis, config in self.data["rules"]["tiers"].items():
            for floor in config["floors"]:
                self.assertIn(floor["when"]["q"], self.question_ids)
        for gate in self.data["gates"]:
            self.assertGreaterEqual(len(gate["rows"]), 3, f"{gate['id']} has too few rows")
            for row in gate["rows"]:
                for area_id in row["areas"]:
                    self.assertIn(area_id, self.area_ids, f"{gate['id']} names unknown area {area_id}")

    def test_every_question_has_an_option_or_free_text_and_guidance(self):
        for question in self.data["questions"]:
            self.assertGreaterEqual(len(question["options"]), 2, question["id"])
            self.assertTrue(question["text"].strip())
            self.assertIn(question["id"], self.data["rules"]["unknown_guidance"],
                          f"{question['id']} has no way to close it")

    def test_synonyms_and_family_priors_point_at_real_archetypes(self):
        for term, target in SYNONYMS.items():
            self.assertIn(target, self.archetypes, f"synonym {term!r} → unknown archetype {target!r}")
        for _nature, family in FAMILY_BY_NATURE.items():
            self.assertTrue(any(a["family"].startswith(family) for a in self.data["archetypes"]), family)

    def test_the_tailoring_rules_defer_only_what_the_framework_allows(self):
        rules = self.data["rules"]["defers"]
        protected = set(self.data["rules"]["never_defers"])
        self.assertTrue(rules, "the framework's tailoring table must reach the engine")
        for rule in rules:
            self.assertIn(rule["when"]["q"], self.question_ids)
            for value in rule["when"]["in"]:
                options = next(q for q in self.data["questions"] if q["id"] == rule["when"]["q"])["options"]
                self.assertIn(value, [option["value"] for option in options])
            for area_id in rule["areas"]:
                self.assertIn(area_id, self.area_ids)
                self.assertNotIn(area_id, protected, f"{rule['id']} defers an area that never scales down")
            self.assertTrue(rule["reason"].strip())
            self.assertTrue(rule["source"].startswith("ASSESSMENT Part D"))

    def test_a_one_person_team_gets_a_smaller_plan_and_the_reason(self):
        idea = "an internal tool that tracks equipment maintenance for our factory"
        funded = self.planner.plan(idea, {"team": "funded"})
        solo = self.planner.plan(idea, {"team": "solo"})
        self.assertLess(len(solo["required"]), len(funded["required"]))
        self.assertIn("O12", solo["deferred"])
        self.assertNotIn("O12", funded["deferred"])
        self.assertIn("successor", solo["deferred_triggers"]["O12"])
        # The seven that never scale down stay required whoever is holding the laptop.
        for area_id in self.data["rules"]["never_defers"]:
            if area_id in funded["required"]:
                self.assertIn(area_id, solo["required"], f"{area_id} was deferred for a solo team")

    def test_the_stage_changes_what_the_plan_costs(self):
        idea = "an internal tool that tracks equipment maintenance for our factory"
        early = self.planner.plan(idea, {"stage": "idea"})
        building = self.planner.plan(idea, {"stage": "building"})
        self.assertGreater(len(early["deferred"]), len(building["deferred"]))
        self.assertLess(len(early["required"]), len(building["required"]))
        # The operational areas wait, and the plan says why rather than dropping them silently.
        for area_id in ("O1", "O2", "O6"):
            self.assertIn(area_id, early["required"] + list(early["conditional"]) + early["deferred"])
            self.assertNotIn(area_id, early["required"])
            self.assertNotIn(area_id, building["deferred"])
        self.assertIn("idea", early["deferred_triggers"]["O1"].lower())
        self.assertIn("operational", early["deferred_triggers"]["O1"].lower())

    def test_scope_only_moves_on_an_answer_somebody_gave(self):
        idea = "an internal tool that tracks equipment maintenance for our factory"
        silent = self.planner.plan(idea, {})
        reasons = {rule["reason"] for rule in self.data["rules"]["defers"]}
        for area_id, why in silent["deferred_triggers"].items():
            self.assertNotIn(why, reasons, f"{area_id} was deferred by a tailoring rule nobody triggered")

    def test_a_stated_stage_brings_its_reasons_with_it(self):
        idea = "an internal tool that tracks equipment maintenance for our factory"
        early = self.planner.plan(idea, {"stage": "idea"})
        reasons = {rule["reason"] for rule in self.data["rules"]["defers"]}
        deferred_by_tailoring = [area for area, why in early["deferred_triggers"].items() if why in reasons]
        self.assertTrue(deferred_by_tailoring)
        self.assertTrue(all(early["area_states"][area] == "deferred" for area in deferred_by_tailoring))

    def test_an_unanswered_team_question_defers_nothing_on_its_own(self):
        idea = "an internal tool that tracks equipment maintenance for our factory"
        silent = self.planner.plan(idea, {})
        self.assertNotIn("O12", silent["deferred"])

    def test_light_tables_reference_real_areas(self):
        for tier, areas in self.data["rules"]["light_by_complexity"].items():
            for area_id in areas:
                self.assertIn(area_id, self.area_ids, f"light {tier} names {area_id}")


class PlanInvariants(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.planner = Planner()
        cls.plans = {idea: cls.planner.plan(idea) for idea in IDEAS}

    def test_every_area_lands_in_exactly_one_state(self):
        for idea, plan in self.plans.items():
            required, conditional, deferred = set(plan["required"]), set(plan["conditional"]), set(plan["deferred"])
            self.assertFalse(required & conditional, f"{idea}: required∩conditional")
            self.assertFalse(required & deferred, f"{idea}: required∩deferred")
            self.assertFalse(conditional & deferred, f"{idea}: conditional∩deferred")
            self.assertEqual(len(required | conditional | deferred), 72, idea)

    def test_states_agree_with_the_state_map(self):
        for plan in self.plans.values():
            for area_id, state in plan["area_states"].items():
                self.assertEqual(area_id in plan["required"], state == "required", area_id)

    def test_counts_match_the_lists(self):
        for plan in self.plans.values():
            self.assertEqual(plan["counts"]["required"], len(plan["required"]))
            self.assertEqual(plan["counts"]["conditional"], len(plan["conditional"]))
            self.assertEqual(plan["counts"]["deferred"], len(plan["deferred"]))
            self.assertEqual(plan["counts"]["gates"], len(plan["gates"]))

    def test_every_required_area_has_a_reason(self):
        for idea, plan in self.plans.items():
            for area_id in plan["required"]:
                self.assertTrue(plan["reasons"].get(area_id), f"{idea}: {area_id} required with no reason")

    def test_profile_tiers_are_in_range(self):
        for plan in self.plans.values():
            card = plan["profile"]
            self.assertLessEqual(int(card["complexity"]["tier"][1]), 5)
            self.assertLessEqual(int(card["assurance"]["tier"][1]), 4)
            self.assertTrue(1 <= int(card["purpose"]["tier"][1]) <= 7)

    def test_gates_only_mention_areas_in_scope(self):
        for idea, plan in self.plans.items():
            in_scope = set(plan["required"]) | set(plan["conditional"])
            for gate in plan["gates"]:
                for row in gate["rows"]:
                    for area_id in row["applies_to"]:
                        self.assertIn(area_id, in_scope, f"{idea}: {gate['id']} references out-of-scope {area_id}")

    def test_unknowns_are_answerable(self):
        for plan in self.plans.values():
            for unknown in plan["unknowns"]:
                self.assertTrue(unknown["how_to_resolve"].strip())
                self.assertIn(unknown["id"], self.planner.data and [q["id"] for q in self.planner.questions])
            self.assertEqual(len(plan["unknowns"]), len(plan["questions_asked"]))

    def test_actions_are_ordered_and_owned(self):
        for plan in self.plans.values():
            gates = [action["gate"] for action in plan["actions"]]
            self.assertEqual(gates, sorted(gates), "actions must follow gate order")
            for action in plan["actions"]:
                self.assertTrue(action["action"].strip())
                self.assertTrue(action["evidence"].strip())

    def test_role_shares_are_sane(self):
        for plan in self.plans.values():
            total = sum(role["share"] for role in plan["roles"])
            self.assertAlmostEqual(total, 100, delta=2.1, msg=f"shares sum to {total}")

    def test_deterministic(self):
        idea = IDEAS[0]
        first = json.dumps(self.planner.plan(idea), sort_keys=True)
        second = json.dumps(Planner().plan(idea), sort_keys=True)
        self.assertEqual(first, second)

    def test_coverage_names_real_repositories(self):
        for plan in self.plans.values():
            for domain in plan["coverage"]["domains"]:
                for opener in domain["opener"]:
                    self.assertTrue(opener["url"].startswith("https://github.com/"), opener)
                    self.assertTrue(opener["name"].strip())


class Inference(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.planner = Planner()

    def test_inferred_values_are_real_options_with_evidence_in_the_idea(self):
        for idea in IDEAS:
            inferred = self.planner.infer(idea)
            for qid, info in inferred.items():
                question = next(q for q in self.planner.questions if q["id"] == qid)
                self.assertIn(info["value"], [o["value"] for o in question["options"]], qid)
                self.assertIn(info["evidence"].lower(), idea.lower(),
                              f"{qid}: evidence {info['evidence']!r} is not in the idea")

    def test_answers_override_inference(self):
        idea = IDEAS[0]
        plan = self.planner.plan(idea, {"nature": "internal"})
        self.assertEqual(plan["answers"]["nature"], "internal")
        self.assertNotIn("nature", plan["inferred"])
        self.assertNotIn("nature", plan["questions_asked"])

    def test_answering_a_question_removes_it_from_unknowns(self):
        idea = IDEAS[0]
        before = self.planner.plan(idea)
        after = self.planner.plan(idea, {"minors": "no"})
        self.assertEqual(len(after["unknowns"]), len(before["unknowns"]) - 1)

    def test_negative_answers_hold_areas_out_of_scope(self):
        plan = self.planner.plan(IDEAS[0], {"minors": "no", "ai": "none", "decisions_about_people": "no"})
        self.assertNotIn("R10", plan["required"])
        self.assertNotIn("T13", plan["required"])
        self.assertNotIn("R10", plan["conditional"])
        self.assertNotIn("T13", plan["conditional"])
        self.assertIn("R10", plan["deferred"])
        self.assertIn("R10", plan["deferred_triggers"])

    def test_positive_answers_pull_areas_in(self):
        plan = self.planner.plan(IDEAS[5], {"ai": "generative", "minors": "yes"})
        self.assertIn("T13", plan["required"])
        self.assertIn("R10", plan["required"])

    def test_scale_question_controls_complexity(self):
        idea = IDEAS[0]
        small = self.planner.plan(idea, {"scale": "thousands"})
        large = self.planner.plan(idea, {"scale": "millions"})
        self.assertGreater(int(large["profile"]["complexity"]["tier"][1]),
                           int(small["profile"]["complexity"]["tier"][1]))

    def test_archetype_prior_is_named_when_it_disagrees(self):
        plan = self.planner.plan("clinical records software for a small clinic")
        axes = [plan["profile"][key] for key in ("complexity", "assurance", "purpose")]
        named = [axis["note"] for axis in axes if axis.get("note")]
        self.assertTrue(named, "atlas prior disagreed silently")
        self.assertTrue(all("atlas" in note for note in named))


class Classify(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.planner = Planner()

    def test_known_shapes_are_recognised(self):
        expected = {
            "a chat app for teams": "Messaging and chat",
            "clinical records software for a small clinic": "Clinical records (EHR)",
            "a cli that lints terraform": "CLI and developer utility",
            "a mobile app for tracking my gym workouts": "Wellness and fitness tracker",
        }
        for idea, name in expected.items():
            plan = self.planner.plan(idea)
            self.assertEqual(plan["archetype"]["name"], name, idea)

    def test_marketplace_beats_an_incidental_domain_word(self):
        plan = self.planner.plan("a marketplace where farmers sell produce to restaurants, with delivery")
        self.assertEqual(plan["archetype"]["name"], "Two-sided marketplace")

    def test_unmatched_idea_is_labelled_not_invented(self):
        plan = self.planner.plan("a thing for doing stuff with things")
        self.assertEqual(plan["archetype"]["confidence"]["level"], "none")
        self.assertTrue(plan["counts"]["required"] >= 55)

    def test_word_normalisation(self):
        self.assertEqual(words("Marketplaces and Payments"), ["marketplace", "payment"])
        self.assertEqual(words("Boxes"), ["boxe"])


class Rendering(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.planner = Planner()
        cls.plan = cls.planner.plan(IDEAS[0])
        cls.document = render(cls.plan, cls.planner.areas, today="2026-01-01")

    def test_every_area_in_scope_appears(self):
        for area_id in self.plan["required"]:
            self.assertIn(f"**{area_id}**", self.document)

    def test_no_placeholder_or_none_leaks(self):
        for token in ("TODO", "{", "}", "undefined", "None", "null"):
            self.assertNotIn(token, self.document)
        self.assertIsNone(re.search(r"\bnan\b", self.document))
        self.assertIsNone(re.search(r"\bNone\b", self.document))

    def test_document_labels_the_method_and_the_limits(self):
        self.assertIn("## Method and limits", self.document)
        self.assertIn("not legal, financial or tax advice", self.document)
        self.assertIn("GDPR", self.document)
        self.assertIn("verified 2026", self.document)

    def test_generated_date_is_the_date_given(self):
        self.assertIn("Generated 2026-01-01", self.document)

    def test_sections_are_numbered_without_gaps(self):
        # An idea with nothing inferred skips a section; the numbering must not open a hole.
        bare = self.planner.plan("a thing for doing stuff with things")
        document = render(bare, self.planner.areas, today="2026-01-01")
        numbers = [int(match.group(1)) for match in re.finditer(r"^## (\d+) · ", document, re.MULTILINE)]
        self.assertGreaterEqual(len(numbers), 8)
        self.assertEqual(numbers, list(range(1, len(numbers) + 1)))

    def test_summary_is_one_screen(self):
        self.assertEqual(len(summary(self.plan).splitlines()), 5)


class CommandLine(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, "-m", "planner", *args], capture_output=True, text=True)

    def test_quiet_plan_prints_a_summary(self):
        result = self.run_cli("plan", IDEAS[0], "--quiet")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Archetype:", result.stdout)

    def test_json_output_round_trips(self):
        with_subprocess = subprocess.run([sys.executable, "-m", "planner", "plan", IDEAS[0],
                                          "--json", "/tmp/planner-test.json"], capture_output=True, text=True)
        self.assertEqual(with_subprocess.returncode, 0, with_subprocess.stderr)
        with open("/tmp/planner-test.json", encoding="utf-8") as handle:
            data = json.load(handle)
        self.assertEqual(data["idea"], IDEAS[0])
        self.assertIn("required", data)

    def test_bad_answer_is_rejected_with_the_options(self):
        result = self.run_cli("plan", IDEAS[0], "--set", "scale=enormous")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("thousands", result.stderr)

    def test_engine_rejects_a_bad_answer_directly(self):
        with self.assertRaises(ValueError):
            Planner().plan(IDEAS[0], {"ai": "core"})
        with self.assertRaises(ValueError):
            Planner().plan(IDEAS[0], {"colour": "blue"})

    def test_unknown_question_is_rejected(self):
        result = self.run_cli("plan", IDEAS[0], "--set", "colour=blue")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("unknown question", result.stderr)

    def test_questions_command_lists_options(self):
        result = self.run_cli("questions", IDEAS[0])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("[scale", result.stdout)


if __name__ == "__main__":
    unittest.main()
