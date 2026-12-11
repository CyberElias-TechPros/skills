#!/usr/bin/env python3
"""Offline integrity tests for the generated directory.

No network, no GitHub API: these assert that the artifacts on disk are internally
consistent and that the generator still produces what the documents claim.

Run:  cd directory && python3 -m unittest discover -s tests -v
"""
import csv
import glob
import os
import re
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
import catalogue  # noqa: E402  (import after chdir: catalogue lives in ROOT)

def rows(path):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))

class Packs(unittest.TestCase):
    def test_every_pack_has_twenty_slots(self):
        for code, (_label, repos) in catalogue.DOMAINS.items():
            self.assertEqual(len(repos), 20, f"{code} has {len(repos)} slots")

    def test_no_duplicate_inside_a_pack(self):
        for code, (_, repos) in catalogue.DOMAINS.items():
            self.assertEqual(len(repos), len(set(repos)), f"{code} repeats a repository")

    def test_no_org_only_or_malformed_slugs(self):
        for code, (_, repos) in catalogue.DOMAINS.items():
            for slug in repos:
                self.assertRegex(slug, r"^[A-Za-z0-9._-]+/[A-Za-z0-9._-]+$", f"{code}: {slug}")

    def test_domain_pages_have_twenty_rows(self):
        pages = sorted(glob.glob("domains/*.md"))
        self.assertEqual(len(pages), 13)
        for page in pages:
            with open(page, encoding="utf-8") as f:
                n = sum(1 for line in f if "](https://github.com/" in line)
            self.assertEqual(n, 20, page)

class Verification(unittest.TestCase):
    def setUp(self):
        self.ver = {r["repo"]: r for r in rows("verification.csv")}

    def test_every_slot_is_verified(self):
        for code, (_, repos) in catalogue.DOMAINS.items():
            for slug in repos:
                self.assertIn(slug, self.ver, f"{code}: {slug} has no verification row")
                self.assertEqual(self.ver[slug]["exists"], "yes", f"{code}: {slug} does not resolve")

    def test_verification_is_dated(self):
        dates = {r["verified_on"] for r in self.ver.values()}
        self.assertEqual(len(dates), 1, f"mixed verification dates: {dates}")

    def test_no_unneutralised_formula_cells(self):
        for r in self.ver.values():
            for field, value in r.items():
                if value and value[0] in "=+-@":
                    self.fail(f"{r['repo']} field {field} starts with a formula character: {value[:40]}")

class Registry(unittest.TestCase):
    def setUp(self):
        self.reg = rows("registry.csv")

    def test_row_count_matches_slots(self):
        slots = sum(len(v[1]) for v in catalogue.DOMAINS.values())
        self.assertEqual(len(self.reg), slots)

    def test_schema_is_stable(self):
        expected = ["url","name","domain","role_ids","resource_type","compatible_agents","install_method",
                    "licence","last_verified","maintenance_status","security_assessment","quality_score",
                    "dependencies","evaluation_tests","skill_files"]
        self.assertEqual(list(self.reg[0].keys()), expected)

    def test_every_row_carries_evidence(self):
        for r in self.reg:
            self.assertIn("SECURITY.md", r["security_assessment"], r["url"])
            self.assertIn(r["maintenance_status"], ("active","dormant","archived"), r["url"])
            self.assertRegex(r["quality_score"], r"^[1-5]$")

    def test_agent_skill_rows_have_a_skill_count(self):
        for r in self.reg:
            if r["resource_type"] == "Agent skill":
                self.assertRegex(r["skill_files"], r"^\d+$", f"{r['url']} has no SKILL.md count")

class Roles(unittest.TestCase):
    def test_fifty_three_roles_and_one_thousand_sixty_assignments(self):
        self.assertEqual(len(rows("roles/roles.csv")), 53)
        self.assertEqual(len(rows("roles/assignment-matrix.csv")), 1060)

    def test_every_role_gets_twenty(self):
        m = {}
        for r in rows("roles/assignment-matrix.csv"):
            m[r["role_id"]] = m.get(r["role_id"], 0) + 1
        self.assertEqual(len(m), 53)
        self.assertTrue(all(v == 20 for v in m.values()), m)

class Documents(unittest.TestCase):
    def test_links_resolve(self):
        bad = []
        for f in glob.glob("**/*.md", recursive=True):
            base = os.path.dirname(f)
            with open(f, encoding="utf-8") as fh:
                text = fh.read()
            for m in re.finditer(r"\]\(([^)#]+)\)", text):
                target = m.group(1)
                if target.startswith(("http", "mailto")):
                    continue
                if not os.path.exists(os.path.normpath(os.path.join(base, target))):
                    bad.append((f, target))
        self.assertEqual(bad, [], f"broken links: {bad[:5]}")

    def test_no_generator_artifacts(self):
        for f in glob.glob("**/*.md", recursive=True):
            with open(f, encoding="utf-8") as fh:
                text = fh.read()
            self.assertNotIn("AUTO-PROVENANCE", text, f)
            self.assertNotIn("\\n> ", text, f"literal newline escape in {f}")

class Audit(unittest.TestCase):
    def test_hygiene_covers_every_repository(self):
        reg = {r["url"].split("github.com/")[1]: r for r in rows("registry.csv")}
        hyg = {r["repo"] for r in rows("audit/hygiene.csv")}
        self.assertEqual(set(reg) - hyg, set(), "repositories without a hygiene row")

    def test_scan_results_are_for_catalogued_repositories(self):
        reg = {r["url"].split("github.com/")[1] for r in rows("registry.csv")}
        aud = {r["repo"] for r in rows("audit/results.csv")}
        self.assertEqual(aud - reg, set(), "scan results for repositories not in the directory")

if __name__ == "__main__":
    unittest.main(verbosity=2)
