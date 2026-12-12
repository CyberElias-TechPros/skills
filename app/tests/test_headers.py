"""The cache rules and the stamped URLs have to agree, on both hosts.

`vercel.json` is the source of truth for response headers; Cloudflare Pages and Netlify read the
generated `app/www/_headers` instead. This test fails if the two drift apart, if an asset is cached
for a year without a content stamp in its URL, or if the two files that must be revalidated are not.

    python3 -m unittest discover -s app/tests -t .
"""
from __future__ import annotations

import json
import os
import re
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
WWW = os.path.join(ROOT, "app", "www")
sys.path.insert(0, ROOT)

from tools.build_app import STAMPED, STAMPED_HTML, STAMPED_MODULES, headers_file  # noqa: E402


def read(path: str) -> str:
    with open(path, encoding="utf-8") as handle:
        return handle.read()


class HeadersTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        if not os.path.isfile(os.path.join(WWW, "_headers")):
            raise unittest.SkipTest("app/www has not been built: run python3 tools/build_app.py")
        cls.html = read(os.path.join(WWW, "index.html"))
        cls.sw = read(os.path.join(WWW, "sw.js"))
        cls.headers = read(os.path.join(WWW, "_headers"))
        with open(os.path.join(ROOT, "vercel.json"), encoding="utf-8") as handle:
            cls.vercel = json.load(handle)

    def test_the_headers_file_is_generated_from_vercel_json(self):
        self.assertEqual(self.headers, headers_file().decode("utf-8"),
                         "app/www/_headers is stale: run python3 tools/build_app.py")

    def test_every_vercel_rule_reaches_both_hosts(self):
        rules = {(rule["source"], header["key"]): header["value"]
                 for rule in self.vercel["headers"] for header in rule["headers"]}
        self.assertIn(("/(.*)", "Content-Security-Policy"), rules)
        self.assertIn(("/(.*)", "X-Frame-Options"), rules)
        # Each rule's path survives into the Cloudflare file, translated to its syntax.
        for source in ("/sw.js", "/app.js", "/data/(.*)", "/icons/(.*)"):
            rendered = {"/data/(.*)": "/data/*", "/icons/(.*)": "/icons/*"}.get(source, source)
            self.assertIn(f"\n{rendered}\n", f"\n{self.headers}", rendered)
        for key, value in rules.items():
            if key[1] == "Cache-Control":
                self.assertIn(value, self.headers, key[0])

    def test_the_pages_that_change_with_a_deploy_do_not_cache(self):
        for name in ("privacy", "terms", "refunds", "accessibility", "licences"):
            self.assertIn(f"\n/{name}/*\n", "\n" + self.headers, name)

    def test_the_two_files_that_must_revalidate_do_not(self):
        for path, rule in (("/sw.js", "no-cache"), ("/", "no-cache"), ("/index.html", "no-cache")):
            block = re.search(rf"^{re.escape(path)}\n((?:  .*\n)+)", self.headers, re.M)
            self.assertIsNotNone(block, path)
            self.assertIn(f"Cache-Control: {rule}", block.group(1), path)

    def test_a_year_long_cache_only_covers_stamped_urls(self):
        """`immutable` is a promise the URL must keep: an unstamped file may never claim it."""
        year_long = set()
        for block in re.findall(r"^(/\S*)\n((?:  .*\n)+)", self.headers, re.M):
            if "max-age=31536000" in block[1]:
                year_long.add(block[0].lstrip("/"))
        self.assertTrue(year_long, "nothing is cached for a year — the stamp would be pointless")
        self.assertTrue(year_long <= set(STAMPED), year_long - set(STAMPED))

    def test_the_html_stamps_every_asset_it_links(self):
        stamp = re.search(r'"/app\.js\?v=([0-9a-f]{10})"', self.html).group(1)
        for name in STAMPED_HTML:
            self.assertIn(f'"/{name}?v={stamp}"', self.html, name)
            self.assertNotIn(f'"./{name}"', self.html, f"{name} is also referenced unstamped")

    def test_module_imports_carry_the_same_stamp(self):
        stamp = re.search(r'"/app\.js\?v=([0-9a-f]{10})"', self.html).group(1)
        app_js = read(os.path.join(WWW, "app.js"))
        core_js = read(os.path.join(WWW, "core.js"))
        self.assertIn(f"'./core.js?v={stamp}'", app_js)
        self.assertIn(f"'./i18n.js?v={stamp}'", app_js)
        self.assertIn(f"'./lang.js?v={stamp}'", core_js)
        for name in STAMPED_MODULES:
            self.assertNotIn(f"'./{name}'", app_js + core_js, f"{name} is imported unstamped somewhere")

    def test_the_service_worker_precaches_the_same_stamped_urls(self):
        stamp = re.search(r'"/app\.js\?v=([0-9a-f]{10})"', self.html).group(1)
        assets = re.search(r"const ASSETS = \[(.*?)\];", self.sw, re.S).group(1)
        for name in STAMPED:
            self.assertIn(f"'./{name}?v={stamp}'", assets, name)

    def test_the_service_worker_is_itself_stamped_so_a_deploy_reaches_people(self):
        self.assertRegex(self.sw, r"build [0-9a-f]{10}")
        self.assertIn("'./index.html'", self.sw, "the cached shell must stay unstamped")

    def test_the_catalogue_is_cached_for_minutes_and_revalidated(self):
        block = re.search(r"^/data/\*\n((?:  .*\n)+)", self.headers, re.M).group(1)
        self.assertIn("max-age=3600", block)
        self.assertIn("stale-while-revalidate", block)
        self.assertNotIn("immutable", block)


if __name__ == "__main__":
    unittest.main()
