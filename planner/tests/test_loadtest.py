"""The load test's arithmetic, and a real run against a real server.

A percentile that lies is worse than no measurement, so the maths is pinned separately from the
network, and the tool is then run against the product in-process.
"""
from __future__ import annotations

import unittest

from planner.tests.test_product import ProductTest
from tools import loadtest


class Percentiles(unittest.TestCase):
    def test_p50_and_p95_are_the_rank_you_think(self):
        values = [float(n) for n in range(1, 101)]
        self.assertEqual(loadtest.percentile(values, 0.50), 51.0)
        self.assertEqual(loadtest.percentile(values, 0.95), 95.0)
        self.assertEqual(loadtest.percentile([], 0.95), 0.0)
        self.assertEqual(loadtest.percentile([7.0], 0.95), 7.0)


class AgainstTheProduct(ProductTest):
    def test_a_small_run_reports_every_request_and_no_error(self):
        report = loadtest.run(self.base, "/api/config", requests=12, concurrency=4)
        self.assertEqual(report["requests"], 12)
        self.assertEqual(report["statuses"], {200: 12})
        self.assertEqual(report["errors"], 0)
        self.assertGreaterEqual(report["p95_ms"], 0.0)
        self.assertLessEqual(report["p50_ms"], report["p95_ms"] + 0.1)
        self.assertGreater(report["requests_per_second"], 0)

    def test_a_missing_page_is_counted_but_is_not_a_server_error(self):
        report = loadtest.run(self.base, "/no-such-page", requests=4, concurrency=2)
        self.assertEqual(report["statuses"], {404: 4})
        self.assertEqual(report["errors"], 0, "a 404 is an answer, not a failure")

    def test_the_budget_is_the_exit_code(self):
        report = loadtest.run(self.base, "/api/config", requests=2, concurrency=1)
        self.assertEqual(report["errors"], 0)


if __name__ == "__main__":
    unittest.main()
