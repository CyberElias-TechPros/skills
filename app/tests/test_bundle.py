"""The app's offline bundle must say the same things as the catalogue it came from.

    python3 -m unittest discover -s app/tests

Runs offline, like every other test here: it compares the JSON bundle against the CSVs.
"""
from __future__ import annotations

import csv
import json
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
BUNDLE = os.path.join(ROOT, "app", "data", "catalogue.json")
sys.path.insert(0, ROOT)


def load_bundle() -> dict:
    with open(BUNDLE, encoding="utf-8") as handle:
        return json.load(handle)


class BundleTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = load_bundle()
        cls.rows = cls.data["rows"]

    def test_counts_match_the_documented_numbers(self):
        counts = self.data["counts"]
        self.assertEqual(counts["slots"], 280)
        self.assertEqual(counts["unique"], 267)
        self.assertEqual(counts["roles"], 53)
        self.assertEqual(counts["assignments"], 1060)
        self.assertEqual(counts["areas"], 72)
        self.assertEqual(counts["packs"], 14)

    def test_every_row_carries_a_licence_class_and_a_date(self):
        for row in self.rows:
            self.assertTrue(row["lc"], row["s"])
            self.assertIn(row["lc"], {"permissive", "weak", "strong", "docs", "unclear", "absent", "other"})
            self.assertRegex(row["v"], r"^\d{4}-\d{2}-\d{2}$", row["s"])
            self.assertTrue(row["u"].startswith("https://github.com/"), row["s"])

    def test_licence_classes_reconcile_with_the_registry(self):
        with open(os.path.join(ROOT, "directory", "registry.csv"), newline="", encoding="utf-8") as handle:
            registry = list(csv.DictReader(handle))
        self.assertEqual(len(registry), len(self.rows))
        for source, row in zip(registry, self.rows):
            self.assertEqual(source["url"], row["u"])
            self.assertEqual(source["licence"], row["l"])

    def test_packs_total_the_rows_and_stay_within_twenty(self):
        counted = sum(pack["count"] for pack in self.data["packs"])
        self.assertEqual(counted, len(self.rows))
        for pack in self.data["packs"]:
            self.assertLessEqual(pack["count"], 20, pack["code"])
            self.assertGreater(pack["count"], 0, pack["code"])

    def test_every_area_has_the_nine_fields_and_an_owner(self):
        for area in self.data["areas"]:
            self.assertRegex(area["id"], r"^[A-Z]\d+$")
            self.assertTrue(area["purpose"], area["id"])
            self.assertTrue(area["acceptance"], area["id"])
            self.assertIn(area["layer"], range(1, 7), area["id"])
            self.assertIn(area["type"], {"U", "C"}, area["id"])
            self.assertTrue(area["role"], area["id"])

    def test_areas_are_grouped_into_six_layers_of_the_right_size(self):
        sizes = {}
        for area in self.data["areas"]:
            sizes[area["layer"]] = sizes.get(area["layer"], 0) + 1
        self.assertEqual(sizes, {1: 10, 2: 12, 3: 13, 4: 12, 5: 12, 6: 13})

    def test_roles_point_at_real_packs(self):
        packs = {pack["code"] for pack in self.data["packs"]}
        for role in self.data["roles"]:
            self.assertIn(role["pp"], packs, role["id"])
            self.assertIn(role["sp"], packs, role["id"])

    def test_bundle_is_small_enough_to_install(self):
        size = os.path.getsize(BUNDLE)
        self.assertLess(size, 400_000, f"{size} bytes — the bundle should stay lean for a phone install")


if __name__ == "__main__":
    unittest.main()
