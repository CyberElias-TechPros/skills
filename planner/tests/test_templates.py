"""Templates: ten starting points whose stated scope is the scope the engine produces."""
from __future__ import annotations

import unittest

from planner.engine import Planner
from planner.templates import TEMPLATES, get, list_templates


class TemplateTests(unittest.TestCase):
    def test_ten_templates_with_unique_ids(self):
        self.assertEqual(len(TEMPLATES), 10)
        self.assertEqual(len({item["id"] for item in TEMPLATES}), 10)

    def test_every_template_produces_a_plan(self):
        planner = Planner()
        for template in list_templates():
            with self.subTest(template=template["id"]):
                plan = planner.plan(template["idea"], template["answers"])
                self.assertEqual(plan["counts"]["required"], template["scope"]["required"])
                self.assertEqual(plan["profile"]["card"], template["profile"])
                self.assertGreaterEqual(len(plan["required"]), 50)

    def test_an_unknown_template_is_not_invented(self):
        self.assertIsNone(get("no-such-template"))

    def test_the_scope_varies_enough_to_be_worth_choosing(self):
        scopes = {item["scope"]["required"] for item in list_templates()}
        self.assertGreater(len(scopes), 2, "if every template produced the same scope, the choice is theatre")


if __name__ == "__main__":
    unittest.main()
