"""Ask the plan: quotations with sources, or an honest "it does not say"."""
from __future__ import annotations

import unittest

from planner.ask import ask
from planner.compose import compose
from planner.engine import Planner

IDEA = "a health app where patients record symptoms and share them with their clinician"


class AskTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.planner = Planner()
        cls.plan = cls.planner.plan(IDEA)
        cls.composed = compose(cls.plan["idea"], cls.plan, cls.planner.areas, None)["sections"]

    def run_ask(self, question, limit=4):
        return ask(self.plan, self.composed, question, areas=self.planner.areas, limit=limit)

    def test_an_answer_is_quoted_from_the_plan(self):
        result = self.run_ask("what evidence closes privacy?")
        self.assertTrue(result["grounded"])
        for item in result["passages"]:
            if item["kind"] == "accountable role":
                self.assertIn(self.planner.areas[item["id"]]["roleLabel"], item["text"])
                continue
            self.assertIn(item["text"][:40], self.plan_text(), item["text"][:60])

    def plan_text(self) -> str:
        texts = []
        for area in self.planner.areas.values():
            texts.extend(str(area.get(field) or "") for field in ("requirement", "evidence", "risks", "options"))
        for section in self.composed.values():
            texts.append(str(section))
        return "\n".join(texts)

    def test_every_passage_cites_where_it_can_be_checked(self):
        result = self.run_ask("retention and deletion of health records")
        self.assertTrue(result["passages"])
        for item in result["passages"]:
            self.assertTrue(item["source"])
            self.assertTrue(item["id"])
            self.assertIn(item["kind"], ("area requires", "area evidence that closes it", "area risks",
                                         "area options", "accountable role", "gate", "composed section",
                                         "unanswered question"))

    def test_a_question_the_plan_does_not_answer_says_so(self):
        result = self.run_ask("what is the carbon footprint of the datacentre?")
        self.assertFalse(result["grounded"])
        self.assertEqual(result["passages"], [])
        self.assertIn("does not", result["note"])

    def test_the_owner_of_an_area_is_answered_from_the_plan(self):
        result = self.run_ask("who owns security?")
        self.assertTrue(result["grounded"])
        joined = " ".join(item["text"] for item in result["passages"])
        self.assertIn("Security", joined)

    def test_it_never_invents_a_number(self):
        result = self.run_ask("what is the revenue projection for 2031?")
        for item in result["passages"]:
            self.assertNotIn("2031", item["text"], "a quotation must not acquire a figure from the question")

    def test_it_is_deterministic(self):
        self.assertEqual(self.run_ask("payments and refunds"), self.run_ask("payments and refunds"))

    def test_nonsense_is_not_answered_with_a_guess(self):
        result = self.run_ask("zzzz qqqq")
        self.assertFalse(result["grounded"])


if __name__ == "__main__":
    unittest.main()
