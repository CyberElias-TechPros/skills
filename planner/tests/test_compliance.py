"""Starter compliance documents: honest, deterministic, and impossible to mistake for a certification."""
from __future__ import annotations

import unittest

from planner.compose import compose
from planner.compliance import CAVEAT, ASVS, WCAG, pack
from planner.engine import Planner

IDEA = "a health app where patients share symptom diaries with their clinician"


class ComplianceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.planner = Planner()
        cls.plan = cls.planner.plan(IDEA)
        cls.composed = compose(cls.plan["idea"], cls.plan, cls.planner.areas, None)["sections"]
        cls.pack = pack(cls.plan, cls.composed, today="2026-12-10", areas=cls.planner.areas)

    def document(self, name):
        return next(doc for doc in self.pack["documents"] if doc["id"] == name)

    def test_four_documents_with_the_roles_that_sign_them(self):
        ids = [doc["id"] for doc in self.pack["documents"]]
        self.assertEqual(ids, ["dpia", "data-map", "wcag", "asvs"])
        for doc in self.pack["documents"]:
            self.assertTrue(doc["owner"])
            self.assertTrue(doc["filename"].endswith(".md"))

    def test_every_document_says_it_is_not_legal_advice(self):
        for doc in self.pack["documents"]:
            self.assertIn("not from legal advice", doc["markdown"], doc["id"])
        self.assertIn(CAVEAT, self.pack["index"])

    def test_the_dpia_names_the_risks_the_framework_names(self):
        text = self.document("dpia")["markdown"]
        self.assertIn("## 5. Risks the framework already names", text)
        self.assertIn("TODO", text)
        self.assertIn("Data protection impact assessment", text)

    def test_the_data_map_uses_this_plans_entities(self):
        text = self.document("data-map")["markdown"]
        self.assertIn("| Entity |", text)
        self.assertNotIn("No data entities", text)

    def test_the_accessibility_checklist_covers_all_three_levels_of_effort(self):
        text = self.document("wcag")["markdown"]
        for ref, _ in WCAG["Perceivable"][:2]:
            self.assertIn(ref, text)
        self.assertIn("not checked", text)

    def test_every_asvs_chapter_is_listed(self):
        text = self.document("asvs")["markdown"]
        for ref, _, _ in ASVS:
            self.assertIn(f"| {ref} |", text)

    def test_unfilled_rows_are_counted_not_hidden(self):
        self.assertGreater(self.pack["missing"], 20)
        self.assertIn("Rows left to fill", self.pack["index"])

    def test_the_pack_is_deterministic(self):
        again = pack(self.plan, self.composed, today="2026-12-10", areas=self.planner.areas)
        self.assertEqual([doc["markdown"] for doc in again["documents"]],
                         [doc["markdown"] for doc in self.pack["documents"]])

    def test_without_a_composed_section_the_gap_is_stated(self):
        bare = pack(self.plan, None, today="2026-12-10", areas=self.planner.areas)
        self.assertIn("No data entities are recorded", bare["documents"][1]["markdown"])


if __name__ == "__main__":
    unittest.main()
