"""The planner half of the shared shell.

The catalogue and the planner are one product with two deployments. The planner learns its brand,
navigation and footer from `identity.json`, and links back to the catalogue only when it is told where
the catalogue lives — never by inventing a URL.
"""
from __future__ import annotations

import os
import unittest
from unittest import mock

from planner.tests.test_product import ProductTest


class SharedShell(ProductTest):
    def footer(self, shell: dict, heading: str) -> dict:
        return next(group for group in shell["footer"] if group["heading"] == heading)

    def test_the_config_carries_the_one_identity(self):
        status, data, _ = self.call("GET", "/api/config")
        self.assertEqual(status, 200, data)
        shell = data["shell"]
        self.assertEqual(shell["name"], "AI Skills")
        self.assertEqual(shell["planner"], "AI Skills Planner")
        self.assertTrue(shell["tagline"])
        self.assertEqual([group["heading"] for group in shell["footer"]],
                         ["Planner", "Catalogue", "Trust", "Project"])
        labels = [item["label"] for item in shell["nav"]]
        self.assertEqual(labels, ["Plan", "Skills", "Pricing"])

    def test_without_a_catalogue_url_nothing_pretends_to_be_one(self):
        with mock.patch.dict(os.environ, {"PLANNER_CATALOGUE_URL": ""}):
            shell = self.app.shell()
        self.assertEqual(shell["catalogue_url"], "")
        for group in shell["footer"]:
            for link in group["links"]:
                self.assertFalse(link["href"].startswith("/"), f"{group['heading']}: {link['href']}")
        self.assertEqual(self.footer(shell, "Catalogue")["links"][0]["label"], "Catalogue source")

    def test_a_configured_catalogue_makes_every_shared_link_absolute(self):
        with mock.patch.dict(os.environ, {"PLANNER_CATALOGUE_URL": "https://catalogue.example/"}):
            shell = self.app.shell()
        self.assertEqual(shell["catalogue_url"], "https://catalogue.example")
        catalogue = self.footer(shell, "Catalogue")["links"]
        self.assertEqual(catalogue[0]["href"], "https://catalogue.example/")
        self.assertIn("https://catalogue.example/packs/", [link["href"] for link in catalogue])
        trust = self.footer(shell, "Trust")["links"]
        self.assertEqual(trust[0]["href"], "https://catalogue.example/privacy/")
        self.assertTrue(all(link["href"].startswith("https://catalogue.example/") for link in trust))

    def test_the_header_and_footer_are_rendered_from_the_config(self):
        with open(os.path.join(os.path.dirname(__file__), "..", "product", "web", "app.js"),
                  encoding="utf-8") as handle:
            source = handle.read()
        self.assertIn("siteFooter()", source)
        self.assertIn("shell.catalogue", source)
        self.assertIn("shell.footer", source)


if __name__ == "__main__":
    unittest.main()
