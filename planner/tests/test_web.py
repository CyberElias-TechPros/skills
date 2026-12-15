"""The UI is served by the same process as the engine, so its endpoints are testable without a browser."""
from __future__ import annotations

import json
import os
import re
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

from planner.web.server import Handler


class WebServer(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.httpd = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.port = cls.httpd.server_address[1]
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()

    def get(self, path: str):
        return urllib.request.urlopen(f"http://127.0.0.1:{self.port}{path}", timeout=20)

    def post(self, path: str, payload: dict):
        body = json.dumps(payload).encode()
        request = urllib.request.Request(f"http://127.0.0.1:{self.port}{path}", data=body,
                                         headers={"Content-Type": "application/json"})
        return urllib.request.urlopen(request, timeout=20)

    def test_index_and_assets_are_served(self):
        for path, needle in (("/", b"<title>App planner"), ("/app.js", b"function"), ("/styles.css", b"--ink")):
            with self.subTest(path=path):
                self.assertIn(needle, self.get(path).read())

    def test_head_answers_without_a_body(self):
        request = urllib.request.Request(f"http://127.0.0.1:{self.port}/", method="HEAD")
        with urllib.request.urlopen(request, timeout=20) as response:
            self.assertEqual(response.status, 200)
            self.assertEqual(response.read(), b"")

    def test_questions_endpoint_matches_the_spec(self):
        payload = json.load(self.get("/api/questions"))
        self.assertEqual(len(payload["questions"]), 24)
        self.assertIn("options", payload["questions"][0])

    def test_plan_endpoint_returns_plan_markdown_and_areas(self):
        payload = json.load(self.post("/api/plan", {"idea": "a marketplace where farmers sell produce"}))
        self.assertIn("required", payload["plan"])
        self.assertIn("# App plan", payload["markdown"])
        self.assertIn("S1", payload["areas"])
        self.assertEqual(payload["plan"]["idea"], "a marketplace where farmers sell produce")

    def test_answers_change_the_plan(self):
        base = json.load(self.post("/api/plan", {"idea": "a mobile app for tracking gym workouts"}))["plan"]
        scoped = json.load(self.post("/api/plan", {"idea": "a mobile app for tracking gym workouts",
                                                   "answers": {"minors": "yes"}}))["plan"]
        self.assertIn("R10", scoped["required"])
        self.assertNotIn("R10", base["required"])

    def test_bad_answers_are_rejected_with_400(self):
        with self.assertRaises(urllib.error.HTTPError) as caught:
            self.post("/api/plan", {"idea": "a mobile app for tracking gym workouts", "answers": {"scale": "huge"}})
        self.assertEqual(caught.exception.code, 400)
        self.assertIn("thousands", json.load(caught.exception)["error"])

    def test_short_idea_is_rejected(self):
        with self.assertRaises(urllib.error.HTTPError) as caught:
            self.post("/api/plan", {"idea": "app"})
        self.assertEqual(caught.exception.code, 400)

    def test_unknown_route_is_404(self):
        with self.assertRaises(urllib.error.HTTPError) as caught:
            self.get("/nope")
        self.assertEqual(caught.exception.code, 404)

    def test_every_element_the_script_reaches_for_exists_in_the_page(self):
        here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(here, "web", "app.js"), encoding="utf-8") as handle:
            script = handle.read()
        with open(os.path.join(here, "web", "index.html"), encoding="utf-8") as handle:
            page = handle.read()
        # The page ships static ids; the script also builds elements with ids of its own.
        ids = set(re.findall(r'id="([^"]+)"', page)) | set(re.findall(r'id="([^"]+)"', script))
        used = set(re.findall(r'\$\("#([A-Za-z0-9_-]+)"\)', script))
        used |= set(re.findall(r'querySelector\("#([A-Za-z0-9_-]+)"\)', script))
        self.assertTrue(used, "no element lookups found — did app.js change shape?")
        self.assertFalse(used - ids, f"app.js looks for ids the page does not have: {sorted(used - ids)}")

    def test_assets_the_page_loads_are_served(self):
        page = self.get("/").read().decode()
        for asset in re.findall(r'(?:src|href)="(/[^"]+)"', page):
            with self.subTest(asset=asset):
                self.assertEqual(self.get(asset).status, 200)

    def test_no_frame_headers_that_break_embedding(self):
        headers = {key.lower(): value for key, value in self.get("/").headers.items()}
        self.assertNotIn("x-frame-options", headers)
        self.assertNotIn("content-security-policy", headers)


if __name__ == "__main__":
    unittest.main()
