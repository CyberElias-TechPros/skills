"""Model access: a keyless gateway, a fallback chain, and composing section by section.

Free endpoints are the normal case for a self-hosted planner — a local gateway in front of a dozen
providers, most of them needing no key, all of them slower and more fragile than a paid one. These
tests run a real HTTP server that behaves like that, so the chain logic is exercised over the wire
rather than against a mock object.
"""
from __future__ import annotations

import contextlib
import io
import json
import os
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from planner import ai
from planner.ai import Chain, Model, ModelError, env_config, list_models
from planner.compose import SECTIONS, compose, compose_sectioned
from planner.engine import Planner


class Gateway(BaseHTTPRequestHandler):
    """An OpenAI-shaped endpoint whose models misbehave in the ways free ones do."""

    def log_message(self, *args):  # silence
        pass

    def _json(self, status: int, payload: dict) -> None:
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path.rstrip("/").endswith("/models"):
            self.server.calls.append(("GET", dict(self.headers), None))
            return self._json(200, {"object": "list",
                                    "data": [{"id": name, "object": "model"} for name in self.server.models]})
        self._json(404, {"error": "not found"})

    def do_POST(self):
        length = int(self.headers.get("Content-Length") or 0)
        body = json.loads(self.rfile.read(length) or b"{}")
        model = body.get("model", "")
        self.server.calls.append(("POST", dict(self.headers), model))
        kind = self.server.behaviors.get(model, "ok")
        if kind == "500":
            return self._json(500, {"error": {"message": "upstream provider is having a day"}})
        if kind == "empty":
            return self._json(200, {"choices": [{"message": {"content": ""}}]})
        if kind == "prose":
            return self._json(200, {"choices": [{"message": {"content": "Certainly! Here is a plan: it depends."}}]})
        content = json.dumps(self.server.replies.get(model, {"ok": True}))
        self._json(200, {"choices": [{"message": {"content": content}}],
                         "usage": {"prompt_tokens": 10, "completion_tokens": 5}})


class GatewayCase(unittest.TestCase):
    models = ["kilo", "ovh", "horde"]
    behaviors: dict = {}

    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(("127.0.0.1", 0), Gateway)
        cls.server.models = list(cls.models)
        cls.server.behaviors = dict(cls.behaviors)
        cls.server.calls = []
        cls.server.replies = {}
        cls.base = f"http://127.0.0.1:{cls.server.server_address[1]}/v1"
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self):
        self.server.calls.clear()
        self.server.replies.clear()
        self.saved = {key: os.environ.get(key) for key in
                      ("PLANNER_AI_PROVIDER", "PLANNER_AI_MODEL", "PLANNER_AI_KEY",
                       "PLANNER_AI_BASE_URL", "PLANNER_AI_SECTIONED", "PLANNER_AI_ATTEMPTS")}
        for key in self.saved:
            os.environ.pop(key, None)

    def tearDown(self):
        for key, value in self.saved.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value

    def env(self, models: str, key: str = "", **extra):
        os.environ.update({"PLANNER_AI_MODEL": models, "PLANNER_AI_BASE_URL": self.base,
                           "PLANNER_AI_PROVIDER": "openai"})
        if key:
            os.environ["PLANNER_AI_KEY"] = key
        for name, value in extra.items():
            os.environ[name] = str(value)


class KeylessTests(GatewayCase):
    def test_a_keyless_gateway_gets_no_authorization_header(self):
        self.env("kilo")
        model = ai.load()
        self.assertTrue(model.available)
        text = model.complete("system", "user")
        self.assertTrue(text)
        posts = [call for call in self.server.calls if call[0] == "POST"]
        self.assertEqual(len(posts), 1)
        self.assertNotIn("Authorization", posts[0][1])
        self.assertNotIn("authorization", {k.lower(): v for k, v in posts[0][1].items()})

    def test_a_key_that_says_none_is_no_key(self):
        for placeholder in ("none", "NONE", "-", "no-key"):
            with self.subTest(placeholder=placeholder):
                self.env("kilo", key=placeholder)
                self.assertEqual(env_config()["key"], "")
                self.assertTrue(ai.load().available)

    def test_the_model_list_is_readable(self):
        self.env("kilo")
        seed = Model(provider="openai", base_url=self.base, timeout=5)
        self.assertEqual(list_models(seed), ["kilo", "ovh", "horde"])
        self.assertTrue(any(call[0] == "GET" for call in self.server.calls))


class FallbackTests(GatewayCase):
    behaviors = {"kilo": "500", "ovh": "prose"}

    def test_a_broken_model_is_skipped_and_the_next_one_answers(self):
        self.env("kilo,ovh,horde")
        chain = ai.load()
        parsed, _ = chain.complete_json("system", "user")
        self.assertTrue(parsed)
        self.assertEqual([call[2] for call in self.server.calls if call[0] == "POST"],
                         ["kilo", "ovh", "ovh", "horde"])
        # OVH was asked twice: once, and once more after the JSON repair told it what was wrong.
        self.assertEqual(chain.candidates[0].name, "horde")

    def test_the_model_that_answered_is_promoted(self):
        self.env("kilo,ovh,horde")
        chain = ai.load()
        chain.complete_json("system", "user")
        self.server.calls.clear()
        chain.complete_json("system", "user")
        self.assertEqual([call[2] for call in self.server.calls if call[0] == "POST"], ["horde"])

    def test_an_empty_answer_is_not_an_answer(self):
        self.server.behaviors["kilo"] = "empty"
        try:
            self.env("kilo,horde")
            chain = ai.load()
            self.assertTrue(chain.complete("system", "user"))
            self.assertIn("horde", [call[2] for call in self.server.calls if call[0] == "POST"])
        finally:
            self.server.behaviors["kilo"] = "500"

    def test_every_model_failing_is_said_plainly(self):
        self.env("kilo,ovh")
        with self.assertRaises(ModelError) as caught:
            ai.load().complete_json("system", "user")
        message = str(caught.exception)
        self.assertIn("every configured model failed", message)
        self.assertIn("kilo", message)
        self.assertIn("ovh", message)


class DiscoveryTests(GatewayCase):
    behaviors = {"kilo": "500"}

    def test_auto_takes_the_endpoints_own_order(self):
        self.env("auto")
        chain = Chain.from_env()
        self.assertTrue(chain.auto)
        self.assertEqual(chain.describe()["models"], [])
        # A client asking "is there a model?" before discovery must not be told "none".
        self.assertEqual(chain.describe()["provider"], "openai")
        self.assertTrue(chain.complete("system", "user"))
        self.assertEqual(chain.candidates[0].name, "ovh")
        # Discovered in the endpoint's order, then reordered by success: ovh answered, so ovh leads.
        self.assertEqual(sorted(chain.describe()["models"]), ["horde", "kilo", "ovh"])
        self.assertEqual(chain.describe()["models"][0], "ovh")
        self.assertIn(("GET", None), [(call[0], call[2]) for call in self.server.calls])

    def test_auto_respects_the_attempt_limit(self):
        self.env("auto", PLANNER_AI_ATTEMPTS=1)
        chain = Chain.from_env()
        with self.assertRaises(ModelError):
            chain.complete("system", "user")
        self.assertEqual([call[2] for call in self.server.calls if call[0] == "POST"], ["kilo"])


class SectionedTests(GatewayCase):
    """A free model writes one section; the framework keeps the rest."""

    def model(self):
        class Stub(Model):
            def __init__(self):
                super().__init__(provider="openai", name="stub")

            def complete_json(self, system, user, max_tokens=6000):
                self.seen = getattr(self, "seen", []) + [user[-400:]]
                if "`risks`" in user:
                    raise ModelError("the model returned nothing usable")
                if "`use_cases`" in user:
                    return {"use_cases": [
                        {"name": f"Model use case {index}", "actor": "runner", "goal": "train safely",
                         "preconditions": [], "steps": [], "alternatives": [], "postconditions": [],
                         "areas": ["S1"]} for index in (1, 2, 3)]}, "{}"
                return {}, "{}"

        return Stub()

    def test_one_section_written_and_one_left_as_a_draft(self):
        planner = Planner()
        plan = planner.plan("a mobile app that helps new runners train without injury")
        composed = compose(plan["idea"], plan, planner.areas, self.model(), per_section=True)
        sections, meta = composed["sections"], composed["meta"]

        self.assertEqual(meta["source"], "mixed")
        self.assertEqual(meta["sections"]["use_cases"], "model")
        self.assertEqual(meta["sections"]["risks"], "framework")
        self.assertIn("Model use case 1", json.dumps(sections["use_cases"]))
        self.assertTrue(sections["risks"], "the framework draft fills the section the model dropped")
        self.assertTrue(all(sections[key] for key in SECTIONS), "no section is empty")
        self.assertTrue(any("risks" in warning for warning in meta["warnings"]))
        self.assertFalse(meta["degraded"], "a partial success is not a failure")

    def test_each_call_asks_for_one_section_only(self):
        planner = Planner()
        plan = planner.plan("a marketplace where farmers sell produce to restaurants")
        stub = self.model()
        compose_sectioned(plan["idea"], plan, planner.areas, stub, sections=["use_cases", "risks"])
        self.assertEqual(len(stub.seen), 2)
        self.assertTrue(all("Return ONLY the JSON for the key" in prompt for prompt in stub.seen))

    def test_a_section_that_comes_back_empty_is_a_failure_not_a_blank(self):
        planner = Planner()
        plan = planner.plan("a cli that lints terraform")

        class Silent(Model):
            def __init__(self):
                super().__init__(provider="openai", name="silent")

            def complete_json(self, system, user, max_tokens=6000):
                return {}, "{}"

        composed = compose(plan["idea"], plan, planner.areas, Silent(), per_section=True)
        self.assertEqual(composed["meta"]["source"], "framework")
        self.assertTrue(composed["meta"]["degraded"])
        self.assertTrue(all(composed["sections"][key] for key in SECTIONS))


class ComposeTests(GatewayCase):
    def test_a_failed_model_still_produces_a_labelled_draft(self):
        self.server.behaviors["kilo"] = "500"
        try:
            self.env("kilo")
            planner = Planner()
            plan = planner.plan("a marketplace where farmers sell produce to restaurants")
            chain = ai.load()
            chain.candidates[0].timeout = 5
            composed = compose(plan["idea"], plan, planner.areas, chain, per_section=False)
            self.assertEqual(composed["meta"]["source"], "framework")
            self.assertTrue(composed["meta"]["degraded"])
            self.assertIn("framework draft", " ".join(composed["meta"]["warnings"]))
            self.assertTrue(all(composed["sections"][key] for key in SECTIONS))
        finally:
            self.server.behaviors["kilo"] = "ok"

    def test_a_working_model_writes_the_sections(self):
        self.env("kilo")
        planner = Planner()
        plan = planner.plan("a marketplace where farmers sell produce to restaurants")
        reply = {"summary": {"title": "Farm to kitchen", "one_liner": "Produce, delivered.",
                             "audience": "restaurants", "problem": "[assumption] demand unproven",
                             "solution": "a marketplace", "success_metric": "orders per week",
                             "areas": ["S1"], "out_of_scope": [], "risks": []}}
        self.server.replies["kilo"] = reply
        composed = compose(plan["idea"], plan, planner.areas, ai.load())
        # The model answered one pass with only a summary. Rather than ship eleven empty sections,
        # the composer asks it again section by section and keeps what it gets: one section is the
        # model's, the rest stay the framework's own wording.
        self.assertEqual(composed["meta"]["source"], "mixed")
        self.assertEqual(composed["sections"]["summary"]["title"], "Farm to kitchen")
        self.assertEqual(composed["meta"]["sections"]["summary"], "model")
        self.assertEqual(composed["meta"]["sections"]["risks"], "framework")
        self.assertTrue(any("one pass produced" in warning for warning in composed["meta"]["warnings"]))
        self.assertGreater(composed["meta"]["usage"]["calls"], 0)


class CommandTests(GatewayCase):
    """`planner ai` is the one command an operator runs to answer: will this machine write?"""

    def run_command(self, argv):
        from planner import cli
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            code = cli.main(argv)
        return code, buffer.getvalue()

    def test_it_lists_models_and_probes_them(self):
        self.env("auto")
        code, text = self.run_command(["ai", "--models", "--probe"])
        self.assertEqual(code, 0)
        self.assertIn("kilo", text)
        self.assertIn("ovh", text)
        self.assertIn("answers", text)
        self.assertIn("verdict:", text)

    def test_it_reports_a_dead_endpoint_rather_than_raising(self):
        os.environ.update({"PLANNER_AI_PROVIDER": "openai", "PLANNER_AI_MODEL": "nowhere",
                           "PLANNER_AI_BASE_URL": "http://127.0.0.1:9/v1", "PLANNER_AI_TIMEOUT": "2"})
        code, text = self.run_command(["ai", "--probe"])
        self.assertEqual(code, 1)
        self.assertIn("fails", text)
        self.assertIn("verdict:", text)

    def test_without_any_configuration_it_says_framework_drafts(self):
        for key in ("PLANNER_AI_PROVIDER", "PLANNER_AI_MODEL", "PLANNER_AI_BASE_URL", "PLANNER_AI_KEY"):
            os.environ.pop(key, None)
        code, text = self.run_command(["ai"])
        self.assertEqual(code, 0)
        self.assertIn("framework drafts", text)


if __name__ == "__main__":
    unittest.main()
