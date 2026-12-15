"""The catalogue and the planner are one product, and this file is what keeps them that way.

One identity, one navigation, one footer, one palette. The planner is a separate deployment, so the
cross-links are configuration, not assumption: absent when there is no planner URL, present and real
when there is. A palette that drifts is a product that looks like two, so the values are compared
against the catalogue's light theme rather than trusted.
"""
from __future__ import annotations

import json
import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)

from tools import prerender  # noqa: E402


def block(source: str, selector: str) -> dict[str, str]:
    """The custom properties of the first `selector { ... }` block, without nested braces."""
    start = source.index(selector)
    body = source[source.index("{", start) + 1:]
    body = body[:body.index("}")]
    return dict(re.findall(r"(--[\w-]+)\s*:\s*([^;]+);", body))


class Identity(unittest.TestCase):
    def test_there_is_one_identity_and_both_surfaces_load_it(self):
        with open(os.path.join(ROOT, "identity.json"), encoding="utf-8") as handle:
            identity = json.load(handle)
        self.assertEqual(identity["name"], "AI Skills")
        self.assertEqual(identity["planner"], "AI Skills Planner")
        self.assertEqual(prerender.IDENTITY, identity)
        self.assertEqual(prerender.SITE_NAME, identity["name"])
        self.assertEqual(prerender.REPOSITORY, identity["repository"])

    def test_the_identity_is_complete(self):
        with open(os.path.join(ROOT, "identity.json"), encoding="utf-8") as handle:
            identity = json.load(handle)
        for key in ("name", "planner", "tagline", "repository", "security", "docs"):
            self.assertTrue(identity.get(key), key)
        self.assertGreaterEqual(len(identity["catalogueNav"]), 4)
        self.assertGreaterEqual(len(identity["plannerNav"]), 3)
        for group in ("explore", "trust", "project"):
            self.assertTrue(identity["footer"][group], group)
        labels = [item["label"] for item in identity["catalogueNav"]]
        self.assertEqual(len(labels), len(set(labels)), "a navigation with two identical labels")
        for item in identity["catalogueNav"]:
            if item["href"].startswith("/"):
                page = os.path.join(ROOT, "app", "www", item["href"].strip("/"), "index.html")
                self.assertTrue(os.path.isfile(page) or not os.path.isdir(os.path.join(ROOT, "app", "www")),
                                f"{item['label']} points at a page the build does not write")


class Navigation(unittest.TestCase):
    def test_the_navigation_is_generated_from_the_identity(self):
        nav = prerender._nav("")
        for item in prerender.IDENTITY["catalogueNav"]:
            self.assertIn(f'>{item["label"]}</a>', nav)
            self.assertIn(f'href="{item["href"]}"', nav)

    def test_the_planner_appears_only_when_it_is_configured(self):
        self.assertNotIn("AI Skills Planner</a>", prerender._nav(""))
        with_planner = prerender._nav("https://planner.example")
        self.assertIn('href="https://planner.example"', with_planner)
        self.assertIn("AI Skills Planner</a>", with_planner)

    def test_the_shell_hides_the_planner_until_it_exists(self):
        shell = '<a data-planner-link href="#" hidden>Plan</a><nav class="foot-col" data-planner-column hidden>'
        self.assertEqual(prerender.configure_shell(shell, ""), shell)
        shown = prerender.configure_shell(shell, "https://planner.example")
        self.assertIn('href="https://planner.example"', shown)
        self.assertNotIn("data-planner-link href=\"#\"", shown)
        self.assertNotIn("data-planner-column hidden", shown)


class Footer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(os.path.join(ROOT, "app", "index.html"), encoding="utf-8") as handle:
            cls.shell = handle.read()

    def test_the_shell_carries_the_shared_footer(self):
        self.assertIn('<footer class="site-footer">', self.shell)
        for heading in ("Explore", "Planner", "Trust", "Project"):
            self.assertIn(f"<h2>{heading}</h2>", self.shell)

    def test_the_footer_offers_the_pages_that_have_to_exist(self):
        for path in ("privacy", "terms", "refunds", "accessibility", "licences"):
            self.assertIn(f'href="/{path}/"', self.shell, path)

    def test_the_footer_labels_match_the_identity(self):
        with open(os.path.join(ROOT, "identity.json"), encoding="utf-8") as handle:
            identity = json.load(handle)
        for group in ("trust", "project"):
            for item in identity["footer"][group]:
                self.assertIn(f'>{item["label"]}</a>', self.shell, f'{group}: {item["label"]}')


class Palette(unittest.TestCase):
    """The planner is the catalogue's light theme: same ink, paper, rules and accent."""

    def test_the_two_stylesheets_share_one_palette(self):
        with open(os.path.join(ROOT, "app", "styles.css"), encoding="utf-8") as handle:
            catalogue = block(handle.read(), "[data-theme='light']")
        with open(os.path.join(ROOT, "planner", "product", "web", "styles.css"), encoding="utf-8") as handle:
            planner = block(handle.read(), ":root")
        mapping = {
            "--ink": "--text", "--ink-soft": "--text-dim", "--ink-faint": "--muted",
            "--paper": "--bg", "--card": "--surface", "--line": "--border",
            "--accent": "--teal", "--green": "--teal",
        }
        for theirs, ours in mapping.items():
            self.assertEqual(planner[theirs].strip(), catalogue[ours].strip(),
                             f"planner {theirs} no longer matches catalogue {ours}")

    def test_the_rule_between_them_is_the_same_colour(self):
        with open(os.path.join(ROOT, "app", "styles.css"), encoding="utf-8") as handle:
            catalogue = block(handle.read(), "[data-theme='light']")
        with open(os.path.join(ROOT, "planner", "product", "web", "styles.css"), encoding="utf-8") as handle:
            planner = block(handle.read(), ":root")
        for value in ("--border", "--text", "--bg"):
            self.assertIn(catalogue[value], (planner["--line"], planner["--ink"], planner["--paper"]))


if __name__ == "__main__":
    unittest.main()
