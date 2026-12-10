"""Review enforces the rules a meeting erodes: linkable evidence, dated unknowns, no self-signing, expiry."""
from __future__ import annotations

import json
import unittest

from planner.engine import Planner
from planner.review import register_template, render_review, review

TODAY = "2026-12-10"


def filled_register(plan, gates=("G0", "G1"), state="E", date="2026-12-01", reviewers=True):
    register = register_template(plan)
    for key in register["items"]:
        if key.split("/")[0] in gates:
            register["items"][key] = {"state": state, "artefact": f"Record for {key}",
                                      "url": "https://example.org/record", "date": date, "owner": "PM"}
    if reviewers:
        for gate_id in register["gates"]:
            register["gates"][gate_id]["reviewer"] = "Ada (not the builder)"
    return register


class ReviewRules(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.planner = Planner()
        cls.plan = cls.planner.plan("an internal tool for our support team to manage customer tickets")

    def gate(self, result, gate_id):
        return next(gate for gate in result["gates"] if gate["id"] == gate_id)

    def test_no_register_blocks_everything_and_says_so(self):
        result = review(self.plan, {}, today=TODAY)
        self.assertEqual(result["summary"]["pass"], 0)
        self.assertEqual(result["summary"]["first_gate_not_open"], "G0")
        self.assertTrue(any("No register" in note for note in result["notes"]))

    def test_linkable_evidence_opens_a_gate(self):
        result = review(self.plan, filled_register(self.plan, ("G0",)), today=TODAY)
        self.assertEqual(self.gate(result, "G0")["verdict"], "pass")
        self.assertEqual(self.gate(result, "G1")["verdict"], "blocked")

    def test_an_artefact_without_a_date_is_not_evidence(self):
        register = filled_register(self.plan, ("G0",))
        register["items"]["G0/Problem"].pop("date")
        result = review(self.plan, register, today=TODAY)
        row = next(row for row in self.gate(result, "G0")["rows"] if row["required"] == "Problem")
        self.assertEqual(row["state"], "X")
        self.assertIn("no date", "; ".join(row["reasons"]))
        self.assertEqual(self.gate(result, "G0")["verdict"], "blocked")

    def test_evidence_dated_in_the_future_is_refused(self):
        register = filled_register(self.plan, ("G0",), date="2027-06-01")
        result = review(self.plan, register, today=TODAY)
        row = self.gate(result, "G0")["rows"][0]
        self.assertEqual(row["state"], "X")
        self.assertIn("future", "; ".join(row["reasons"]))

    def test_stale_evidence_opens_the_gate_with_a_condition(self):
        register = filled_register(self.plan, ("G0",), date="2025-01-01")
        result = review(self.plan, register, today=TODAY)
        self.assertEqual(self.gate(result, "G0")["verdict"], "pass with conditions")
        reasons = self.gate(result, "G0")["rows"][0]["reasons"]
        self.assertTrue(any("days old" in reason for reason in reasons), reasons)

    def test_decided_is_enough_for_g0_to_g3_and_not_beyond(self):
        register = filled_register(self.plan, ("G0", "G1", "G2", "G3", "G4"), state="D")
        result = review(self.plan, register, today=TODAY)
        self.assertEqual(self.gate(result, "G2")["verdict"], "pass with conditions")
        self.assertEqual(self.gate(result, "G3")["verdict"], "pass with conditions")
        self.assertEqual(self.gate(result, "G4")["verdict"], "blocked")
        self.assertTrue(any("not verified" in blocker["why"] for blocker in result["blockers"]))

    def test_an_open_unknown_passes_only_if_it_is_not_critical(self):
        register = filled_register(self.plan, ("G0",))
        register["items"]["G0/Problem"] = {"state": "O", "owner": "PM", "date": "2026-12-20"}
        result = review(self.plan, register, today=TODAY)
        self.assertEqual(self.gate(result, "G0")["verdict"], "pass with conditions")

        register["items"]["G0/Problem"]["critical"] = True
        result = review(self.plan, register, today=TODAY)
        self.assertEqual(self.gate(result, "G0")["verdict"], "blocked")
        self.assertTrue(any(blocker["item"] == "Problem" and "critical" in blocker["why"]
                            for blocker in result["blockers"]))

    def test_an_undated_unknown_is_absent_not_open(self):
        register = filled_register(self.plan, ("G0",))
        register["items"]["G0/Problem"] = {"state": "O", "owner": "PM"}
        result = review(self.plan, register, today=TODAY)
        row = next(row for row in self.gate(result, "G0")["rows"] if row["required"] == "Problem")
        self.assertEqual(row["state"], "X")
        self.assertIn("undated unknown", "; ".join(row["reasons"]))

    def test_self_signing_is_refused_from_g3(self):
        register = filled_register(self.plan, ("G0", "G1", "G2", "G3"), reviewers=False)
        result = review(self.plan, register, today=TODAY)
        gate = self.gate(result, "G3")
        self.assertEqual(gate["verdict"], "blocked")
        self.assertTrue(any("self-signing" in reason for reason in gate["reasons"]))
        register["gates"]["G3"]["reviewer"] = "Ada"
        self.assertEqual(self.gate(review(self.plan, register, today=TODAY), "G3")["verdict"], "pass")

    def test_a_waiver_opens_the_gate_with_a_condition(self):
        register = filled_register(self.plan, ("G0",))
        register["items"]["G0/Honesty"] = {"state": "X"}
        register["waivers"].append({"gate": "G0", "item": "Honesty", "gap": "no pre-mortem",
                                    "why": "pilot week", "control": "pre-mortem before G1",
                                    "owner": "PM", "closes": "2026-12-31"})
        result = review(self.plan, register, today=TODAY)
        gate = self.gate(result, "G0")
        self.assertEqual(gate["verdict"], "pass with conditions")
        self.assertEqual(gate["waivers"][0]["item"], "Honesty")

    def test_a_waiver_without_a_control_is_not_a_waiver(self):
        register = filled_register(self.plan, ("G0",))
        register["items"]["G0/Honesty"] = {"state": "X"}
        register["waivers"].append({"gate": "G0", "item": "Honesty", "gap": "no pre-mortem",
                                    "why": "pilot week", "control": "", "owner": "PM", "closes": "2026-12-31"})
        result = review(self.plan, register, today=TODAY)
        self.assertEqual(self.gate(result, "G0")["verdict"], "blocked")
        self.assertTrue(any("compensating control" in reason for reason in self.gate(result, "G0")["reasons"]))

    def test_an_expired_waiver_fails_the_gate(self):
        register = filled_register(self.plan, ("G0",))
        register["items"]["G0/Honesty"] = {"state": "X"}
        register["waivers"].append({"gate": "G0", "item": "Honesty", "gap": "no pre-mortem", "why": "pilot",
                                    "control": "pre-mortem soon", "owner": "PM", "closes": "2026-11-01"})
        result = review(self.plan, register, today=TODAY)
        gate = self.gate(result, "G0")
        self.assertEqual(gate["verdict"], "failed")
        self.assertIn("expired", gate["reasons"][0])

    def test_template_covers_every_item_the_plan_can_be_reviewed_against(self):
        template = register_template(self.plan)
        expected = {f"{gate['id']}/{row['required']}" for gate in self.plan["gates"] for row in gate["rows"]}
        self.assertEqual(set(template["items"]), expected)
        for entry in template["items"].values():
            self.assertEqual(set(entry), {"state", "artefact", "url", "date", "owner", "critical"})
        self.assertEqual(set(template["gates"]), {gate["id"] for gate in self.plan["gates"]})
        json.dumps(template)  # must be a file a person can edit

    def test_the_document_states_the_rules_and_the_next_move(self):
        result = review(self.plan, filled_register(self.plan, ("G0",)), today=TODAY)
        document = render_review(result)
        self.assertIn("first gate you cannot open is **G1**", document)
        self.assertIn("waiver without a control is a failure", document)
        self.assertIn("E evidenced · D decided", document)
        self.assertNotIn("None", document)


if __name__ == "__main__":
    unittest.main()
