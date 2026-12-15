"""The app's skill atlas has to be true, tailored and reproducible.

A skill that cites a repository which is not in the catalogue, a command that does not exist, or a
file path that moved is worse than no skill: an agent follows it and breaks the build. So every claim
here is checked against the repository itself:

    python3 -m unittest app.tests.test_skill_atlas
"""
from __future__ import annotations

import json
import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ATLAS = os.path.join(ROOT, "skills", "atlas")
sys.path.insert(0, ROOT)

from tools import build_atlas  # noqa: E402

with open(os.path.join(ROOT, "app", "data", "catalogue.json"), encoding="utf-8") as handle:
    CATALOGUE = json.load(handle)

ROWS = {row["s"]: row for row in CATALOGUE["rows"]}
ROWS_BY_PACK = {(row["p"], row["s"]): row for row in CATALOGUE["rows"]}
PACKS = {pack["code"] for pack in CATALOGUE["packs"]}
AREAS = {area["id"] for area in CATALOGUE["areas"]}
PATH_PREFIX = re.compile(r"^(app|tools|planner|deploy|docs|directory|router|bin|\.github|skills|store|android|site|plugin)/")


def skill_files() -> dict[str, str]:
    found: dict[str, str] = {}
    for name in os.listdir(ATLAS):
        path = os.path.join(ATLAS, name, "SKILL.md")
        if os.path.isfile(path):
            with open(path, encoding="utf-8") as handle:
                found[name] = handle.read()
    return found


class AtlasTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.skills = skill_files()
        with open(os.path.join(ATLAS, "manifest.json"), encoding="utf-8") as handle:
            cls.manifest = json.load(handle)
        cls.entries = {entry["slug"]: entry for entry in cls.manifest["skills"]}

    def test_manifest_and_files_agree(self):
        self.assertEqual(self.manifest["count"], len(self.skills))
        self.assertEqual(set(self.entries), set(self.skills))
        for slug, text in self.skills.items():
            self.assertIn(f"name: {slug}", text, slug)

    def test_front_matter_is_installable(self):
        for slug, text in self.skills.items():
            self.assertTrue(text.startswith("---\n"), slug)
            head = text.split("---\n", 2)[1]
            fields = dict(line.split(": ", 1) for line in head.splitlines() if ": " in line and not line.startswith("  "))
            self.assertEqual(fields["name"], slug)
            self.assertTrue(fields["description"], slug)
            self.assertLessEqual(len(fields["description"]), 1024, slug)
            self.assertEqual(fields["license"], "CC-BY-4.0")
            self.assertIn(f"pack: {self.entries[slug]['pack']}", text, slug)
            self.assertIn("domain-master: skills/", text, slug)

    def test_every_skill_has_ten_or_more_verified_sources(self):
        for slug, text in self.skills.items():
            rows = re.findall(r"^\| \[`([^`]+)`\]\((https://github.com/[^)]+)\) \| ([^|]+) \| ([^|]+) \| ([^|]+) \|",
                              text, re.M)
            self.assertGreaterEqual(len(rows), build_atlas.MIN_SOURCES, f"{slug} has {len(rows)} sources")
            pack = self.entries[slug]["pack"].replace("-20", "")
            for repo, url, licence, state, verified in rows:
                with self.subTest(skill=slug, repo=repo):
                    self.assertIn((pack, repo), ROWS_BY_PACK,
                                  f"{slug} cites a repository outside {pack}-20")
                    row = ROWS_BY_PACK[(pack, repo)]
                    self.assertEqual(url, row["u"])
                    self.assertEqual(licence.strip(), f'{row["l"]} ({row["lc"]})')
                    self.assertEqual(state.strip(), row["m"])
                    self.assertEqual(verified.strip(), row ["v"])

    def test_sources_come_from_the_skill_s_declared_pack(self):
        for slug, entry in self.entries.items():
            pack = entry["pack"].replace("-20", "")
            for repo in entry["sources"]:
                self.assertIn((pack, repo), ROWS_BY_PACK, f"{slug} cites {repo} from another pack")

    def test_packs_masters_and_areas_exist(self):
        for slug, entry in self.entries.items():
            self.assertIn(entry["pack"].replace("-20", ""), PACKS, slug)
            self.assertTrue(os.path.isfile(os.path.join(ROOT, entry["master"])), f"{slug}: {entry['master']}")
            for area in entry["areas"]:
                self.assertIn(area, AREAS, f"{slug}: {area}")

    def test_every_file_a_skill_points_at_exists(self):
        missing = []
        for slug, text in self.skills.items():
            for token in re.findall(r"`([^`]+)`", text):
                token = token.strip()
                if not PATH_PREFIX.match(token) or "<" in token or "*" in token:
                    continue
                if not os.path.exists(os.path.join(ROOT, token.rstrip("/"))):
                    missing.append(f"{slug}: {token}")
        self.assertEqual(missing, [], "a skill points at a path that does not exist")

    def test_every_gate_command_exists(self):
        allowed = ("python3", "cd", "sh", "gh", "./bin/lint", "PATH=", "npx")
        missing = []
        for slug, text in self.skills.items():
            block = re.search(r"## Gates.*?```console\n(.*?)```", text, re.S)
            self.assertIsNotNone(block, f"{slug} has no gates")
            for line in block.group(1).strip().splitlines():
                self.assertTrue(line.startswith(allowed), f"{slug}: {line}")
                for token in line.split():
                    if (token.startswith(("tools/", "deploy/", "bin/")) and "." in token
                            and not os.path.exists(os.path.join(ROOT, token))):
                        missing.append(f"{slug}: {token}")
        self.assertEqual(missing, [], "a gate runs a script that does not exist")

    def test_the_atlas_is_reproducible(self):
        files = build_atlas.build()
        stale = []
        for path, content in files.items():
            current = None
            if os.path.isfile(path):
                with open(path, "rb") as handle:
                    current = handle.read()
            if current != content:
                stale.append(os.path.relpath(path, ROOT))
        self.assertEqual(stale, [], "run python3 tools/build_atlas.py")
        on_disk = {os.path.relpath(os.path.join(ATLAS, name, "SKILL.md"), ROOT)
                   for name in os.listdir(ATLAS) if os.path.isdir(os.path.join(ATLAS, name))}
        self.assertEqual(on_disk - {os.path.relpath(path, ROOT) for path in files}, set(),
                         "a skill file exists that the generator does not produce")

    def test_every_skill_says_when_to_use_it_and_what_not_to_do(self):
        for slug, text in self.skills.items():
            for section in ("## When to use this", "## What this app already does", "## Procedure",
                            "## Anti-patterns in this app", "## Sources —"):
                self.assertIn(section, text, f"{slug} is missing {section}")
            self.assertGreaterEqual(len(re.findall(r"^\d+\. ", text, re.M)), 4, f"{slug} has too few steps")


if __name__ == "__main__":
    unittest.main()
