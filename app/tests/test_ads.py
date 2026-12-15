"""AdSense is a switch, and this file holds both positions of it.

The default build must be provably ad-free: no markup, no script, no `ads.txt`, no ad origin in the
policy. The enabled build must be just as provable: one labelled unit on content pages only, behind
consent, with the policy widened by exactly the ad network's origins and nothing else.
"""
from __future__ import annotations

import json
import os
import re
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)

from tools import ads, prerender  # noqa: E402

CLIENT = "ca-pub-1234567890123456"
SLOT = "1234567890"


def shell() -> str:
    with open(os.path.join(ROOT, "app", "index.html"), encoding="utf-8") as handle:
        return handle.read()


class OffByDefault(unittest.TestCase):
    def test_the_config_is_the_single_switch(self):
        with open(os.path.join(ROOT, "site.config.json"), encoding="utf-8") as handle:
            configured = (json.load(handle).get("ads") or {})
        self.assertEqual(ads.current()["client"], ads.normalize(configured.get("client", "")))
        if not configured.get("client"):
            self.assertIsNone(ads.ads_txt(""))

    def test_the_default_shell_has_no_advertising(self):
        page = prerender.configure_shell(shell(), "", "", "")
        self.assertNotIn("adsbygoogle", page)
        self.assertNotIn("pagead2", page)
        self.assertNotIn("google-adsense-account", page)
        self.assertNotIn("./ads.js", page)
        self.assertIn('data-ad-settings href="#" hidden', page)

    def test_the_default_policy_names_no_ad_origin(self):
        self.assertEqual(ads.csp(""), ads.STRICT_CSP)
        self.assertNotIn("google", ads.csp(""))

    def test_the_built_bundle_matches_the_switch(self):
        www = os.path.join(ROOT, "app", "www")
        if not os.path.isfile(os.path.join(www, "index.html")):
            self.skipTest("bundle not built")
        with open(os.path.join(www, "index.html"), encoding="utf-8") as handle:
            page = handle.read()
        configured = bool(ads.current()["client"])
        self.assertEqual("adsbygoogle" in page, configured)
        self.assertEqual(os.path.exists(os.path.join(www, "ads.txt")), configured)
        self.assertEqual(os.path.exists(os.path.join(www, "ads.js")), configured)


class WhenEnabled(unittest.TestCase):
    def test_one_labelled_unit_and_one_loader(self):
        page = prerender.configure_shell(shell(), "", CLIENT, SLOT)
        self.assertEqual(page.count('class="adsbygoogle"'), 1)
        self.assertIn(f'data-ad-client="{CLIENT}"', page)
        self.assertIn(f'data-ad-slot="{SLOT}"', page)
        self.assertIn("Advertisement</span>", page)
        self.assertIn(f'<meta name="google-adsense-account" content="{CLIENT}">', page)
        self.assertEqual(page.count('src="./ads.js"'), 1)
        self.assertNotIn('data-ad-settings href="#" hidden', page)

    def test_the_policy_widens_by_the_ad_origins_and_nothing_else(self):
        page = prerender.configure_shell(shell(), "", CLIENT, SLOT)
        policy = re.search(r'http-equiv="Content-Security-Policy" content="([^"]+)"', page).group(1)
        self.assertIn("pagead2.googlesyndication.com", policy)
        self.assertIn("frame-src", policy)
        self.assertIn("default-src 'self'", policy)
        self.assertIn("base-uri 'none'", policy)
        self.assertNotIn("unsafe-eval", policy)

    def test_configuring_twice_does_not_stack_units(self):
        once = prerender.configure_shell(shell(), "", CLIENT, SLOT)
        twice = prerender.configure_shell(once, "", CLIENT, SLOT)
        self.assertEqual(twice.count('class="adsbygoogle"'), 1)
        self.assertEqual(twice.count('src="./ads.js"'), 1)

    def test_only_content_pages_can_carry_ads(self):
        for path in ("/repo/gatling/gatling/", "/area/D1/", "/role/a1/", "/pack/PD/"):
            self.assertTrue(ads.eligible(path), path)
        for path in ("/", "/search/", "/saved/", "/compare/", "/audit/", "/faq/", "/privacy/",
                     "/terms/", "/about/", "/404.html", "/plan/", "/more/"):
            self.assertFalse(ads.eligible(path), path)

    def test_ads_txt_is_the_three_fields_google_expects(self):
        self.assertEqual(ads.ads_txt(CLIENT), "google.com, pub-1234567890123456, DIRECT, f08c47fec0942fa0\n")
        self.assertEqual(ads.ads_txt("pub-1234567890123456"), ads.ads_txt(CLIENT))
        self.assertIsNone(ads.ads_txt("not-a-publisher"))

    def test_robots_names_the_two_google_ad_crawlers(self):
        robots = prerender.robots("").decode()
        self.assertIn("User-agent: Mediapartners-Google", robots)
        self.assertIn("User-agent: AdsBot-Google", robots)
        self.assertIn("Allow: /", robots)

    def test_the_unit_is_hidden_until_the_script_decides(self):
        page = prerender.configure_shell(shell(), "", CLIENT, SLOT)
        self.assertIn('<aside class="ad-slot" id="ad-slot" aria-label="Advertisement" hidden>', page)


class TheSwitch(unittest.TestCase):
    def test_enable_and_disable_are_reversible_and_idempotent(self):
        folder = tempfile.mkdtemp()
        config_path = os.path.join(folder, "site.config.json")
        vercel_path = os.path.join(folder, "vercel.json")
        with open(config_path, "w", encoding="utf-8") as handle:
            json.dump({"baseUrl": "https://example.test"}, handle)
        with open(vercel_path, "w", encoding="utf-8") as handle:
            json.dump({"headers": [{"source": "/(.*)", "headers": [
                {"key": "Content-Security-Policy", "value": ads.STRICT_CSP}]}]}, handle)

        ads.enable(CLIENT, SLOT, config_path, vercel_path)
        with open(config_path, encoding="utf-8") as handle:
            self.assertEqual(json.load(handle)["ads"], {"client": CLIENT, "slot": SLOT})
        with open(vercel_path, encoding="utf-8") as handle:
            self.assertIn("pagead2.googlesyndication.com", handle.read())

        ads.enable(CLIENT, SLOT, config_path, vercel_path)
        with open(vercel_path, encoding="utf-8") as handle:
            self.assertEqual(handle.read().count("Content-Security-Policy"), 1)

        ads.disable(config_path, vercel_path)
        with open(config_path, encoding="utf-8") as handle:
            self.assertEqual(json.load(handle)["ads"], {"client": "", "slot": ""})
        with open(vercel_path, encoding="utf-8") as handle:
            self.assertIn(ads.STRICT_CSP, handle.read())
            self.assertNotIn("pagead2", handle.read())

    def test_a_bad_publisher_or_slot_is_refused(self):
        folder = tempfile.mkdtemp()
        config_path = os.path.join(folder, "site.config.json")
        vercel_path = os.path.join(folder, "vercel.json")
        with open(config_path, "w", encoding="utf-8") as handle:
            handle.write("{}")
        with open(vercel_path, "w", encoding="utf-8") as handle:
            handle.write("{}")
        with self.assertRaises(SystemExit):
            ads.enable("nonsense", SLOT, config_path, vercel_path)
        with self.assertRaises(SystemExit):
            ads.enable(CLIENT, "", config_path, vercel_path)


class Consent(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(os.path.join(ROOT, "app", "ads.js"), encoding="utf-8") as handle:
            cls.source = handle.read()

    def test_nothing_is_requested_before_a_choice(self):
        self.assertIn('localStorage.getItem(KEY)', self.source)
        self.assertIn('if (choice === "yes")', self.source)
        self.assertIn("else if (choice === null)", self.source)
        self.assertNotIn("pagead2.googlesyndication.com/pagead/js", self.source.split("loader.src")[0])

    def test_rejecting_loads_nothing(self):
        self.assertIn('remember("no")', self.source)
        self.assertNotIn('remember("no");\n      load();', self.source)

    def test_the_page_type_gate_is_in_the_script_too(self):
        self.assertIn(r"/^\/(repo|area|role|pack)\//", self.source)

    def test_the_android_shell_never_loads_ads(self):
        self.assertIn("window.Capacitor", self.source)
        self.assertIn("slot.remove();", self.source)

    def test_offline_means_no_request(self):
        self.assertIn("navigator.onLine === false", self.source)

    def test_there_is_a_way_to_change_the_choice(self):
        self.assertIn("data-ad-settings", self.source)
        self.assertIn("localStorage.removeItem(KEY)", self.source)

    def test_the_privacy_page_discloses_google_and_how_to_opt_out(self):
        with open(os.path.join(ROOT, "docs", "legal", "privacy.md"), encoding="utf-8") as handle:
            text = handle.read()
        for needle in ("Advertising", "Google", "adssettings.google.com", "aboutads.info", "consent"):
            self.assertIn(needle, text)


if __name__ == "__main__":
    unittest.main()
