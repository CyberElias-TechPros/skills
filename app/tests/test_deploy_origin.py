"""The public origin: configured, or learned from the host, never guessed.

Canonicals, the sitemap and `security.txt` need an absolute origin. `site.config.json` wins when it
has one; on Vercel the production domain is known at build time, so it is used instead of shipping a
half-configured site. A preview deployment has no stable production origin and keeps relative URLs.
"""
from __future__ import annotations

import os
import sys
import unittest
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)

from tools import build_app  # noqa: E402


class Origin(unittest.TestCase):
    def test_an_explicit_base_url_wins_over_the_host(self):
        import json
        import tempfile
        path = os.path.join(tempfile.mkdtemp(), "site.config.json")
        with open(path, "w", encoding="utf-8") as handle:
            json.dump({"baseUrl": "https://chosen.example/"}, handle)
        with mock.patch.dict(os.environ, {"VERCEL_PROJECT_PRODUCTION_URL": "from-host.vercel.app"}), \
                mock.patch.object(build_app, "SITE_CONFIG", path):
            self.assertEqual(build_app.site_base(), "https://chosen.example")

    def test_vercel_learns_its_production_domain(self):
        with mock.patch.dict(os.environ, {"VERCEL_PROJECT_PRODUCTION_URL": "ai-skills.vercel.app"}), \
                mock.patch.object(build_app, "SITE_CONFIG", os.devnull):
            self.assertEqual(build_app.site_base(), "https://ai-skills.vercel.app")

    def test_no_configuration_means_relative_urls(self):
        with mock.patch.dict(os.environ, {}, clear=True), \
                mock.patch.object(build_app, "SITE_CONFIG", os.devnull):
            self.assertEqual(build_app.site_base(), "")

    def test_a_trailing_slash_is_removed(self):
        with mock.patch.dict(os.environ, {"VERCEL_PROJECT_PRODUCTION_URL": "ai-skills.vercel.app/"}), \
                mock.patch.object(build_app, "SITE_CONFIG", os.devnull):
            self.assertEqual(build_app.site_base(), "https://ai-skills.vercel.app")


if __name__ == "__main__":
    unittest.main()
