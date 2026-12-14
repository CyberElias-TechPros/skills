"""One budget, however many workers.

A rate limit kept in process memory is a suggestion: two workers behind a proxy each allow the full
count, and a restart hands an attacker a fresh window. These tests pin the shared version.
"""
from __future__ import annotations

import os
import tempfile
import time
import unittest

from planner.product import auth
from planner.product.db import Store


class SharedRateLimits(unittest.TestCase):
    def setUp(self):
        self.path = os.path.join(tempfile.mkdtemp(), "rates.db")
        self.store = Store(self.path)

    def test_two_limiters_on_one_store_share_the_budget(self):
        first, second = auth.RateLimiter(self.store), auth.RateLimiter(self.store)
        self.assertTrue(first.allow("login:1.2.3.4", 2, 60))
        self.assertTrue(first.allow("login:1.2.3.4", 2, 60))
        self.assertFalse(second.allow("login:1.2.3.4", 2, 60),
                         "a second worker allowed a request the first had already spent")

    def test_the_budget_survives_a_new_store_on_the_same_file(self):
        auth.RateLimiter(self.store).allow("register:1.2.3.4", 1, 60)
        reopened = Store(self.path)
        self.assertFalse(auth.RateLimiter(reopened).allow("register:1.2.3.4", 1, 60),
                         "restarting the process reset the window")

    def test_keys_do_not_spend_each_other_s_budget(self):
        limiter = auth.RateLimiter(self.store)
        self.assertTrue(limiter.allow("forgot:ip-a", 1, 60))
        self.assertTrue(limiter.allow("forgot:ip-b", 1, 60))
        self.assertFalse(limiter.allow("forgot:ip-a", 1, 60))

    def test_the_window_slides(self):
        limiter = auth.RateLimiter(self.store)
        self.assertTrue(limiter.allow("ask:1", 1, 1))
        self.assertFalse(limiter.allow("ask:1", 1, 1))
        time.sleep(1.1)
        self.assertTrue(limiter.allow("ask:1", 1, 1), "an expired hit still counted")

    def test_a_reset_gives_the_key_its_budget_back(self):
        limiter = auth.RateLimiter(self.store)
        self.assertTrue(limiter.allow("login:key", 1, 60))
        self.assertFalse(limiter.allow("login:key", 1, 60))
        limiter.reset("login:key")
        self.assertTrue(limiter.allow("login:key", 1, 60))

    def test_old_rows_are_pruned_on_the_way_in(self):
        with self.store._conn() as conn:  # noqa: SLF001 — the test is about the table
            conn.execute("INSERT INTO rate_limits (key, stamp) VALUES (?, ?)", ("ancient", time.time() - 7200))
        self.assertTrue(auth.RateLimiter(self.store).allow("fresh", 5, 60))
        with self.store._conn() as conn:  # noqa: SLF001
            left = conn.execute("SELECT COUNT(*) FROM rate_limits WHERE key = 'ancient'").fetchone()[0]
        self.assertEqual(left, 0)


if __name__ == "__main__":
    unittest.main()
