"""A deterministic planner can answer 'what changed and why' exactly. That is the point of determinism."""
from __future__ import annotations

import re
import unittest

from planner.diff import diff, render_diff
from planner.engine import Planner

IDEA = "a marketplace where farmers sell produce to restaurants, with delivery and payments"


class PlanDiff(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.planner = Planner()
        cls.base = cls.planner.plan(IDEA)
        cls.areas = cls.planner.areas

    def test_unchanged_plans_say_so(self):
        result = diff(self.base, self.base)
        self.assertTrue(result["identical"])
        self.assertIn("Nothing changed", render_diff(result, self.areas))

    def test_answers_that_widen_scope_show_as_entered(self):
        wider = self.planner.plan(IDEA, {"minors": "yes"})
        result = diff(self.base, wider)
        self.assertFalse(result["identical"])
        self.assertIn("R10", result["scope"]["entered"])
        self.assertIn("minors", result["questions"]["resolved"])
        document = render_diff(result, self.areas)
        self.assertIn("Came into scope", document)
        self.assertIn("Age, minors and vulnerable users", document)

    def test_scope_that_closes_shows_as_left(self):
        required = self.planner.plan(IDEA, {"minors": "yes", "ai": "generative"})
        narrowed = self.planner.plan(IDEA, {"minors": "no", "ai": "none", "decisions_about_people": "no"})
        result = diff(required, narrowed)
        self.assertIn("R10", result["scope"]["left"])
        self.assertIn("T13", result["scope"]["left"])
        document = render_diff(result, self.areas)
        self.assertIn("Left scope", document)
        self.assertIn("AI and ML system design", document)

    def test_a_tier_move_carries_the_reason(self):
        small = self.planner.plan(IDEA, {"scale": "thousands"})
        large = self.planner.plan(IDEA, {"scale": "millions"})
        result = diff(small, large)
        move = next((item for item in result["tiers"] if item["axis"] == "complexity"), None)
        self.assertIsNotNone(move)
        self.assertLess(int(move["from"][1]), int(move["to"][1]))
        self.assertIn("Complexity", render_diff(result, self.areas))

    def test_two_ideas_are_labelled_as_two_ideas(self):
        other = self.planner.plan("a cli that lints terraform")
        document = render_diff(diff(self.base, other), self.areas)
        self.assertIn("Two different ideas are being compared", document)

    def test_roles_that_gain_or_lose_load_are_named(self):
        wider = self.planner.plan(IDEA, {"minors": "yes", "ai": "generative"})
        result = diff(self.base, wider)
        self.assertTrue(result["roles"], "a scope change that moves no ownership is suspicious")
        for move in result["roles"]:
            self.assertNotEqual(move["from"], move["to"])
            self.assertTrue(move["role"])

    def test_the_diff_is_json_serialisable_and_has_no_gaps(self):
        import json

        result = diff(self.base, self.planner.plan(IDEA, {"minors": "yes"}))
        json.dumps(result)
        document = render_diff(result, self.areas)
        for token in ("None", "null", "{", "}"):
            self.assertNotIn(token, document)
        self.assertIsNone(re.search(r"\bnan\b", document))


if __name__ == "__main__":
    unittest.main()
