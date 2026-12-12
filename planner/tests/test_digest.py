"""The living plan: a digest that can only say what the register supports."""
from __future__ import annotations

import unittest

from planner.digest import STALE_DAYS, digest, render_markdown
from planner.engine import Planner
from planner.review import register_template

IDEA = "a marketplace where farmers sell produce to restaurants"


def filled(plan, *, stale: bool = False, open_due: str = "2026-12-20") -> dict:
    register = register_template(plan)
    for index, (key, item) in enumerate(register["items"].items()):
        if index % 3 == 0:
            register["items"][key] = {**item, "state": "E", "artefact": "decision record",
                                      "url": "https://example.com/x",
                                      "date": "2025-01-01" if stale else "2026-11-01", "owner": "PM"}
        elif index % 3 == 1:
            register["items"][key] = {**item, "state": "O", "date": open_due, "owner": "PM"}
    return register


class DigestTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.planner = Planner()
        cls.plan = cls.planner.plan(IDEA)

    def test_an_empty_register_says_nothing_can_be_checked(self):
        data = digest(self.plan, {}, today="2026-12-10")
        self.assertFalse(data["summary"]["evidence_recorded"])
        self.assertEqual(data["summary"]["gates_open"], 0)
        self.assertIn("No evidence register", render_markdown(data))

    def test_evidence_older_than_the_window_is_stale(self):
        data = digest(self.plan, filled(self.plan, stale=True), today="2026-12-10")
        self.assertGreater(data["summary"]["stale_items"], 0)
        self.assertGreater(data["stale"][0]["days"], STALE_DAYS)
        self.assertIn("re-confirm", render_markdown(data))

    def test_fresh_evidence_is_not_stale(self):
        data = digest(self.plan, filled(self.plan, stale=False), today="2026-12-10")
        self.assertEqual(data["summary"]["stale_items"], 0)

    def test_an_overdue_item_comes_first(self):
        data = digest(self.plan, filled(self.plan, open_due="2026-11-01"), today="2026-12-10")
        self.assertGreater(data["summary"]["overdue_items"], 0)
        self.assertEqual(data["next"][0]["state"] in ("O", "X"), True)
        self.assertIn("Needs a person now", render_markdown(data))

    def test_the_digest_reports_movement_between_versions(self):
        narrow = self.planner.plan(IDEA, {"markets": "home", "scale": "thousands"})
        data = digest(narrow, filled(narrow), today="2026-12-10", previous=self.plan,
                      areas=self.planner.areas)
        self.assertFalse(data["changes"]["identical"])
        self.assertTrue(data["changes"]["deferred"] or data["changes"]["unknowns_resolved"])
        self.assertIn("What moved", render_markdown(data))

    def test_signatures_are_reported_by_decision(self):
        signoffs = [
            {"name": "Ada", "role": "CFO", "decision": "approve", "created_at": "2026-12-09T10:00:00"},
            {"name": "Bola", "role": "CTO", "decision": "changes", "created_at": "2026-12-09T11:00:00"},
        ]
        data = digest(self.plan, filled(self.plan), today="2026-12-10", signoffs=signoffs)
        self.assertEqual(data["summary"]["approvals"], 1)
        self.assertEqual(data["summary"]["changes_requested"], 1)
        text = render_markdown(data)
        self.assertIn("Ada", text)
        self.assertIn("asked for changes", text)

    def test_it_is_deterministic(self):
        register = filled(self.plan)
        self.assertEqual(digest(self.plan, register, today="2026-12-10"),
                         digest(self.plan, register, today="2026-12-10"))


if __name__ == "__main__":
    unittest.main()
