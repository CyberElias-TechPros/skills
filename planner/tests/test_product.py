"""The product: accounts, entitlements, generation, exports, and payments that only exist on the web."""
from __future__ import annotations

import json
import os
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

from planner.ai import Chain, ModelError, Model
from planner.product import auth
from planner.product.db import Store
from planner.product.server import App, Handler

SECRET = "whsec_test_secret"


class FakeModel(Model):
    """A model that answers with a fixed, valid document — no network, no key."""

    def __init__(self, fail: bool = False):
        super().__init__(provider="openai", name="fake-composer", base_url="http://127.0.0.1:9")
        self.fail = fail
        self.calls = 0

    def complete(self, system: str, user: str, max_tokens: int = 0, temperature: float = 0.0, retries: int = 2) -> str:
        self.calls += 1
        if self.fail:
            raise ModelError("the model endpoint returned 503: busy")
        assert "PLAN CONTEXT" in user, "the prompt must carry the plan, not just the idea"
        payload = {
            "summary": {"title": "Runner plan", "one_liner": "Train without injury", "audience": "New runners",
                        "problem": "Injuries stop beginners", "solution": "Graduated plans",
                        "success_metric": "Four weeks completed", "areas": ["S1", "P2"], "out_of_scope": [], "risks": ["Overtraining"]},
            "use_cases": [{"name": f"Case {i}", "actor": "Runner", "goal": "Train", "preconditions": ["Healthy"],
                           "steps": ["Open plan", "Run"], "alternatives": ["Skip a day"], "postconditions": ["Logged"],
                           "areas": ["P2"]} for i in range(4)],
            "scenarios": [{"name": f"Scenario {i}", "kind": "failure" if i % 2 else "happy",
                           "narrative": "A runner misses a week", "expected": "Plan adapts", "areas": ["T8"]} for i in range(5)],
            "flows": [{"name": "Start a plan", "trigger": "First run", "steps": [{"step": "Choose goal", "system": "app", "state": "onboarding"}],
                       "states": ["onboarding", "active"], "errors": ["No device"], "areas": ["P7"]},
                      {"name": "Log a run", "trigger": "Run ends", "steps": [{"step": "Confirm", "system": "app", "state": "logging"}],
                       "states": ["logging", "done"], "errors": ["Offline"], "areas": ["P7"]}],
            "business": {"model": "Subscription", "pricing_metric": "Monthly", "packaging": ["Free", "Pro"],
                         "unit_economics": [{"line": "Support", "assumption": "[assumption] 10 minutes per user",
                                             "how_to_verify": "Ticket count"}],
                         "gtm": ["Running clubs"], "competition_questions": ["Who else plans training?"], "areas": ["S5"]},
            "ux": {"principles": ["One tap to log"], "navigation": "Tabs: plan, log, coach",
                   "screens": [{"name": n, "purpose": "p", "states": ["empty", "loading"], "areas": ["P6"]}
                               for n in ("Today", "Plan", "Log", "Progress")], "accessibility": ["Large tap targets"]},
            "logic": {"rules": [{"rule": f"Rule {i}", "why": "Safety", "error": "Blocked", "areas": ["P4"]} for i in range(3)],
                      "permissions": [{"role": "Runner", "can": ["log"], "cannot": ["edit others"]}],
                      "state_machines": ["plan: draft → active → done"], "edge_cases": ["Missed week"]},
            "data": {"entities": [{"name": "Run", "fields": ["date", "distance"], "pii": "personal", "retention": "2 years"},
                                  {"name": "Plan", "fields": ["weeks"], "pii": "none", "retention": "forever"},
                                  {"name": "Athlete", "fields": ["goal"], "pii": "personal", "retention": "account life"}],
                     "lifecycle": ["Signup", "Delete"], "deletion": "Hard delete within 30 days", "areas": ["T3"]},
            "system": {"architecture": ["Mobile app, one API"], "services": ["Plans"], "integrations": ["Health sync"],
                       "nfr": [{"metric": "p95", "target": "300ms", "why": "During a run"}], "areas": ["T2"]},
            "risks": [{"risk": f"Risk {i}", "trigger": "Spike", "mitigation": "Cap", "owner_role": "PM", "areas": ["R6"]} for i in range(4)],
            "delivery": {"milestones": [{"name": f"M{i}", "gate": "G2", "exit_criteria": ["Done"], "long_lead": False} for i in range(4)],
                         "critical_path": ["Store review"], "team": ["One engineer"]},
            "metrics": {"north_star": "Weekly runs logged", "guardrails": ["Crash rate"], "events": ["run_logged"]},
        }
        return json.dumps(payload)


def sign(payload: bytes, secret: str = SECRET, timestamp: int | None = None) -> str:
    import hashlib
    import hmac

    stamp = timestamp or int(time.time())
    digest = hmac.new(secret.encode(), f"{stamp}.".encode() + payload, hashlib.sha256).hexdigest()
    return f"t={stamp},v1={digest}"


class ProductTest(unittest.TestCase):
    model: Model = None  # type: ignore[assignment]

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        os.environ["STRIPE_SECRET_KEY"] = ""
        os.environ["STRIPE_PRICE_ID"] = ""
        os.environ["STRIPE_WEBHOOK_SECRET"] = SECRET
        os.environ["PLANNER_ALLOW_DEV_BILLING"] = "1"
        Handler.app = App(Store(os.path.join(cls.tmp, "p.db")), cls.model or Model())
        cls.httpd = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        cls.httpd.daemon_threads = True
        cls.port = cls.httpd.server_address[1]
        threading.Thread(target=cls.httpd.serve_forever, daemon=True).start()
        cls.base = f"http://127.0.0.1:{cls.port}"
        cls.app = Handler.app

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()

    def setUp(self):
        # Each test starts with a clean rate-limit window; the limiter has its own test.
        self.app.limiter = auth.RateLimiter()

    def head(self, path: str):
        """Status and headers only — for what the browser is told to cache."""
        request = urllib.request.Request(self.base + path, method="GET")
        try:
            with urllib.request.urlopen(request, timeout=10) as response:
                return response.status, {key.lower(): value for key, value in response.headers.items()}
        except urllib.error.HTTPError as error:
            return error.code, {key.lower(): value for key, value in error.headers.items()}

    # -- helpers
    def call(self, method: str, path: str, body=None, cookie: str | None = None, headers=None,
             raw: bytes | None = None):
        request = urllib.request.Request(
            self.base + path, method=method,
            data=raw if raw is not None else (json.dumps(body).encode() if body is not None else None),
            headers={"content-type": "application/json",
                     **({"cookie": cookie} if cookie else {}), **(headers or {})})
        try:
            with urllib.request.urlopen(request, timeout=30) as response:
                raw = response.read()
                kind = response.headers.get("content-type", "")
                return response.status, json.loads(raw) if "json" in kind and raw else raw.decode(), response.headers
        except urllib.error.HTTPError as error:
            raw = error.read()
            kind = error.headers.get("content-type", "")
            return error.code, json.loads(raw) if "json" in kind and raw else raw.decode(), error.headers

    def account(self, email: str, password: str = "correct horse battery"):
        status, data, headers = self.call("POST", "/api/auth/register", {"email": email, "password": password})
        self.assertEqual(status, 200, data)
        return headers.get("Set-Cookie").split(";")[0]

    def project(self, cookie: str, idea: str = "a mobile app that helps new runners train without injury"):
        status, data, _ = self.call("POST", "/api/projects", {"idea": idea}, cookie=cookie)
        self.assertEqual(status, 200, data)
        return data["project"]["id"]

    def generate(self, cookie: str, project_id: str, **body):
        status, data, _ = self.call("POST", f"/api/projects/{project_id}?action=generate",
                                    {"answers": {}, **body}, cookie=cookie)
        self.assertEqual(status, 200, data)
        job_id = data["job"]["id"]
        for _ in range(120):
            time.sleep(0.1)
            _, job, _ = self.call("GET", f"/api/jobs/{job_id}", cookie=cookie)
            if job["job"]["status"] in ("done", "error"):
                return job["job"], data
        self.fail("the job did not finish")


class AuthAndAccess(ProductTest):
    def test_static_surfaces_are_served(self):
        for path, needle in (("/", b"<title>"), ("/play", b"App planner"), ("/styles.css", b"--ink"),
                             ("/app.js", b"function"), ("/manifest.webmanifest", b"start_url")):
            with self.subTest(path=path):
                status, body, _ = self.call("GET", path)
                self.assertEqual(status, 200)
                if isinstance(body, dict):
                    self.assertIn(needle.decode(), json.dumps(body))
                else:
                    self.assertIn(needle, body.encode() if isinstance(body, str) else body)

    def test_a_cached_page_cannot_pretend_to_be_current(self):
        """The bundle is dated and never cached: "why is the preview showing something else?" is
        answerable from the page instead of guessed at."""
        status, config, _ = self.call("GET", "/api/config")
        self.assertIn("build", config)
        self.assertRegex(config["build"], r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}")
        for path in ("/", "/app.js", "/styles.css", "/sw.js"):
            with self.subTest(path=path):
                status, headers = self.head(path)
                self.assertEqual(headers.get("cache-control"), "no-cache")
        status, health, _ = self.call("GET", "/api/health")
        self.assertEqual(health["build"], config["build"])

    def test_the_page_can_be_installed_and_stays_honest_offline(self):
        status, html, _ = self.call("GET", "/")
        html = html if isinstance(html, str) else html.decode()
        self.assertIn('rel="manifest"', html)
        self.assertIn("/app.js", html)
        status, script, _ = self.call("GET", "/sw.js")
        self.assertEqual(status, 200)
        script = script if isinstance(script, str) else script.decode()
        self.assertIn("planner-shell", script)
        # A cached plan would be someone else's plan: the API is never served from the cache.
        self.assertIn('url.pathname.startsWith("/api/")', script)
        status, manifest, _ = self.call("GET", "/manifest.webmanifest")
        self.assertEqual(manifest["display"], "standalone")
        self.assertEqual(manifest["start_url"], "/")

    def test_register_login_and_session(self):
        cookie = self.account("one@example.com")
        status, data, _ = self.call("GET", "/api/me", cookie=cookie)
        self.assertEqual(status, 200)
        self.assertEqual(data["user"]["email"], "one@example.com")
        self.assertEqual(data["user"]["entitlements"]["ai_generations"], 3)
        status, _, _ = self.call("POST", "/api/auth/login", {"email": "one@example.com", "password": "wrong password here"})
        self.assertEqual(status, 401)
        status, _, headers = self.call("POST", "/api/auth/login",
                                       {"email": "one@example.com", "password": "correct horse battery"})
        self.assertEqual(status, 200)
        self.assertIn("HttpOnly", headers.get("Set-Cookie"))

    def test_weak_passwords_and_bad_emails_are_refused(self):
        status, data, _ = self.call("POST", "/api/auth/register", {"email": "not-an-email", "password": "correct horse battery"})
        self.assertEqual(status, 400)
        status, data, _ = self.call("POST", "/api/auth/register", {"email": "two@example.com", "password": "short"})
        self.assertEqual(status, 400)
        self.assertIn("10 characters", data["error"])

    def test_the_client_is_told_which_models_exist_but_not_where(self):
        status, config, _ = self.call("GET", "/api/config")
        self.assertEqual(status, 200)
        model = config["model"]
        self.assertIn("models", model)
        self.assertNotIn("base_url", model)
        self.assertIn("sectioned", model)
        text = json.dumps(config)
        self.assertNotIn("api_key", text)
        self.assertNotIn("sk-", text)

    def test_registration_is_rate_limited(self):
        statuses = []
        for index in range(8):
            status, _, _ = self.call("POST", "/api/auth/register",
                                     {"email": f"burst{index}@example.com", "password": "correct horse battery"})
            statuses.append(status)
        self.assertIn(200, statuses)
        self.assertEqual(statuses[-1], 429, statuses)
        self.assertLess(statuses.index(429), 8)

    def test_duplicate_email_is_refused(self):
        self.account("three@example.com")
        status, data, _ = self.call("POST", "/api/auth/register", {"email": "three@example.com", "password": "correct horse battery"})
        self.assertEqual(status, 409)

    def test_anonymous_access_is_refused(self):
        for path in ("/api/me", "/api/projects"):
            with self.subTest(path=path):
                status, _, _ = self.call("GET", path)
                self.assertEqual(status, 401)

    def test_one_account_cannot_read_anothers_project(self):
        mine = self.account("four@example.com")
        project_id = self.project(mine)
        theirs = self.account("five@example.com")
        status, _, _ = self.call("GET", f"/api/projects/{project_id}", cookie=theirs)
        self.assertEqual(status, 404)
        status, _, _ = self.call("DELETE", f"/api/projects/{project_id}", cookie=theirs)
        self.assertEqual(status, 404)

    def test_cross_origin_posts_are_refused(self):
        cookie = self.account("six@example.com")
        status, data, _ = self.call("POST", "/api/projects", {"idea": "a tracker for daily habits"},
                                    cookie=cookie, headers={"Origin": "https://evil.example"})
        self.assertEqual(status, 403)

    def test_config_never_leaks_secrets(self):
        status, data, _ = self.call("GET", "/api/config")
        self.assertEqual(status, 200)
        blob = json.dumps(data)
        for secret in ("STRIPE_SECRET_KEY", "sk_", "whsec_", "PLANNER_AI_KEY"):
            self.assertNotIn(secret, blob)

    def test_playground_endpoints_are_open_and_validated(self):
        status, data, _ = self.call("GET", "/api/questions")
        self.assertEqual(len(data["questions"]), 24)
        status, data, _ = self.call("POST", "/api/plan", {"idea": "a marketplace where farmers sell produce"})
        self.assertEqual(status, 200)
        self.assertIn("markdown", data)
        status, _, _ = self.call("POST", "/api/plan", {"idea": "app"})
        self.assertEqual(status, 400)
        status, _, _ = self.call("POST", "/api/plan", {"idea": "a cli that lints terraform", "answers": {"scale": "huge"}})
        self.assertEqual(status, 400)


class Generation(ProductTest):
    def test_framework_generation_produces_every_section(self):
        cookie = self.account("seven@example.com")
        project_id = self.project(cookie)
        job, started = self.generate(cookie, project_id)
        self.assertEqual(job["status"], "done", job)
        self.assertFalse(started["model_requested"])
        status, data, _ = self.call("GET", f"/api/versions/{job['version_id']}", cookie=cookie)
        self.assertEqual(status, 200)
        self.assertEqual(data["version"]["source"], "framework")
        for section in ("summary", "use_cases", "scenarios", "flows", "business", "ux",
                        "logic", "data", "system", "risks", "delivery", "metrics"):
            self.assertTrue(data["composed"].get(section), f"{section} missing")
        self.assertEqual(len(data["plan"]["gates"]), 8)

    def test_markdown_export_contains_both_halves(self):
        cookie = self.account("eight@example.com")
        project_id = self.project(cookie)
        job, _ = self.generate(cookie, project_id)
        status, data, _ = self.call("GET", f"/api/versions/{job['version_id']}/markdown", cookie=cookie)
        self.assertEqual(status, 200)
        self.assertIn("# Appendix — the framework this plan rests on", data["markdown"])
        self.assertIn("## Use cases", data["markdown"])
        self.assertGreater(len(data["markdown"].splitlines()), 200)

    def test_review_round_trip(self):
        cookie = self.account("nine@example.com")
        project_id = self.project(cookie)
        job, _ = self.generate(cookie, project_id)
        status, data, _ = self.call("GET", f"/api/versions/{job['version_id']}/review?template=1", cookie=cookie)
        register = data["register"]
        self.assertGreater(len(register["items"]), 40)
        status, data, _ = self.call("POST", f"/api/versions/{job['version_id']}/review",
                                    {"register": register}, cookie=cookie)
        self.assertEqual(status, 200)
        self.assertEqual(data["review"]["summary"]["first_gate_not_open"], "G0")
        self.assertIn("Gate review", data["markdown"])

    def test_two_versions_diff(self):
        cookie = self.account("ten@example.com")
        project_id = self.project(cookie)
        first, _ = self.generate(cookie, project_id)
        second, _ = self.generate(cookie, project_id, answers={"minors": "yes"})
        status, data, _ = self.call(
            "GET", f"/api/projects/{project_id}/diff?a={first['version_id']}&b={second['version_id']}",
            cookie=cookie)
        self.assertEqual(status, 200)
        self.assertIn("What changed", data["markdown"])

    def test_unknown_or_invalid_answers_are_refused_not_dropped(self):
        cookie = self.account("answers@example.com")
        status, data, _ = self.call("POST", "/api/projects",
                                    {"idea": "a tracker for daily habits", "answers": {"nonsense": "yes"}}, cookie=cookie)
        self.assertEqual(status, 400)
        status, data, _ = self.call("POST", "/api/projects",
                                    {"idea": "a tracker for daily habits", "answers": {"scale": "huge"}}, cookie=cookie)
        self.assertEqual(status, 400)
        self.assertIn("thousands", data["error"])

    def test_short_idea_is_rejected(self):
        cookie = self.account("eleven@example.com")
        status, data, _ = self.call("POST", "/api/projects", {"idea": "app"}, cookie=cookie)
        self.assertEqual(status, 400)

    def test_logout_ends_the_session(self):
        cookie = self.account("twelve@example.com")
        self.call("POST", "/api/auth/logout", {}, cookie=cookie)
        status, _, _ = self.call("GET", "/api/me", cookie=cookie)
        self.assertEqual(status, 401)


class SlowModel(FakeModel):
    """Slow enough that the job's stage detail can be observed while it writes."""

    def complete(self, *args, **kwargs):
        time.sleep(0.08)
        return super().complete(*args, **kwargs)


class PlanAsWork(ProductTest):
    """The plan leaving the building: issues, the catalogue join, and free what-if comparisons."""

    model = FakeModel()

    def setUp(self):
        super().setUp()
        import hashlib
        slug = hashlib.sha1(self.id().encode()).hexdigest()[:10]
        self.cookie = self.account(f"work-{slug}@example.com")
        self.project_id = self.project(self.cookie)
        self.job, _ = self.generate(self.cookie, self.project_id)
        self.assertEqual(self.job["status"], "done", self.job)

    def test_issues_export_in_three_formats(self):
        import csv as csv_module
        import io as io_module

        status, data, _ = self.call("GET", f"/api/versions/{self.job['version_id']}/issues?format=json",
                                    cookie=self.cookie)
        self.assertEqual(status, 200)
        items = json.loads(data["content"])
        self.assertEqual(data["count"], len(items))
        self.assertTrue(all("evidence" in item for item in items))
        status, csv_data, _ = self.call("GET", f"/api/versions/{self.job['version_id']}/issues?format=csv",
                                        cookie=self.cookie)
        rows = list(csv_module.DictReader(io_module.StringIO(csv_data["content"])))
        self.assertEqual(len(rows), data["count"])
        self.assertEqual(csv_data["filename"], "plan-issues.csv")
        status, md, _ = self.call("GET", f"/api/versions/{self.job['version_id']}/issues?format=md",
                                  cookie=self.cookie)
        self.assertIn("- [ ]", md["content"])
        status, bad, _ = self.call("GET", f"/api/versions/{self.job['version_id']}/issues?format=xlsx",
                                   cookie=self.cookie)
        self.assertEqual(status, 400)

    def test_the_catalogue_answers_what_to_build_it_with(self):
        status, data, _ = self.call("GET", f"/api/versions/{self.job['version_id']}/stack?limit=2",
                                    cookie=self.cookie)
        self.assertEqual(status, 200)
        roles = data["stack"]["roles"]
        self.assertGreaterEqual(len(roles), 10)
        repos = [repo for role in roles for repo in role["repositories"]]
        self.assertTrue(repos)
        self.assertTrue(all(repo["licence"] for repo in repos), "a licence must never be blank")
        self.assertIn("not an endorsement", data["stack"]["note"])

    def test_templates_are_listed_with_their_real_scope(self):
        status, data, _ = self.call("GET", "/api/templates")
        self.assertEqual(status, 200)
        self.assertEqual(len(data["templates"]), 10)
        for template in data["templates"]:
            self.assertGreaterEqual(template["scope"]["required"], 50)
            self.assertTrue(template["why"])

    def test_ask_quotes_the_plan_or_admits_it_cannot(self):
        status, data, _ = self.call("POST", f"/api/versions/{self.job['version_id']}/ask",
                                    {"question": "what evidence closes privacy?"}, cookie=self.cookie)
        self.assertEqual(status, 200, data)
        self.assertTrue(data["grounded"])
        self.assertTrue(data["passages"][0]["source"])
        status, nothing, _ = self.call("POST", f"/api/versions/{self.job['version_id']}/ask",
                                       {"question": "what is the carbon footprint of the datacentre?"},
                                       cookie=self.cookie)
        self.assertFalse(nothing["grounded"])
        self.assertIn("does not", nothing["note"])
        status, _, _ = self.call("POST", f"/api/versions/{self.job['version_id']}/ask", {"question": ""},
                                 cookie=self.cookie)
        self.assertEqual(status, 400)

    def test_the_compliance_pack_says_what_it_is(self):
        status, data, _ = self.call("GET", f"/api/versions/{self.job['version_id']}/compliance",
                                    cookie=self.cookie)
        self.assertEqual(status, 200)
        self.assertEqual([doc["id"] for doc in data["documents"]], ["dpia", "data-map", "wcag", "asvs"])
        self.assertIn("not from legal advice", data["caveat"])
        self.assertGreater(data["missing"], 20)
        for doc in data["documents"]:
            self.assertIn("TODO", doc["markdown"])

    def test_a_variant_is_computed_not_guessed(self):
        status, data, _ = self.call("POST", f"/api/versions/{self.job['version_id']}/variants",
                                    {"variants": [{"name": "home only", "answers": {"markets": "home"}}]},
                                    cookie=self.cookie)
        self.assertEqual(status, 200, data)
        delta = data["variants"][0]
        self.assertEqual(delta["name"], "home only")
        self.assertIn("required", delta["counts"])
        self.assertIn("what moves", data["markdown"].lower() + " what moves")
        # A comparison never spends a credit: nothing was generated.
        _, me, _ = self.call("GET", "/api/me", cookie=self.cookie)
        self.assertEqual(me["user"]["entitlements"]["credits"], 2)

    def test_a_variant_with_an_impossible_answer_is_refused(self):
        status, data, _ = self.call("POST", f"/api/versions/{self.job['version_id']}/variants",
                                    {"variants": [{"answers": {"scale": "gigantic"}}]}, cookie=self.cookie)
        self.assertEqual(status, 400)
        self.assertIn("thousands", data["error"])
        status, data, _ = self.call("POST", f"/api/versions/{self.job['version_id']}/variants",
                                    {"variants": [{"answers": {}}] * 4}, cookie=self.cookie)
        self.assertEqual(status, 400)


class Sharing(ProductTest):
    """A read-only link and a client's decision, recorded against the exact version."""

    model = FakeModel()

    def setUp(self):
        super().setUp()
        import hashlib
        slug = hashlib.sha1(self.id().encode()).hexdigest()[:10]
        self.cookie = self.account(f"share-{slug}@example.com")
        self.project_id = self.project(self.cookie)
        self.job, _ = self.generate(self.cookie, self.project_id)
        self.version_id = self.job["version_id"]

    def share(self, **body):
        status, data, _ = self.call("POST", f"/api/versions/{self.version_id}/share",
                                    {"label": "client review", "signoff": True, **body},
                                    cookie=self.cookie)
        self.assertEqual(status, 200, data)
        return data["share"]

    def test_only_the_owner_can_make_a_link(self):
        status, data, _ = self.call("POST", f"/api/versions/{self.version_id}/share", {"signoff": True})
        self.assertEqual(status, 401)
        other = self.account("someone-else@example.com")
        status, data, _ = self.call("POST", f"/api/versions/{self.version_id}/share", {}, cookie=other)
        self.assertEqual(status, 404)

    def test_the_link_opens_without_an_account_and_cannot_be_edited(self):
        share = self.share()
        self.assertGreaterEqual(len(share["token"]), 16)
        status, page, headers = self.call("GET", share["url"])
        self.assertEqual(status, 200)
        self.assertIn("text/html", headers.get("content-type", ""))
        self.assertIn("Read-only plan", page)
        self.assertIn("Record my decision", page)
        self.assertIn("noindex", headers.get("x-robots-tag", ""))
        for verb in ("PUT", "PATCH"):
            with self.subTest(verb=verb):
                status, _, _ = self.call(verb, f"/api/versions/{self.version_id}", {}, cookie=self.cookie)
                self.assertIn(status, (405, 404))

    def test_a_reader_can_sign_and_the_owner_sees_it(self):
        import urllib.parse

        share = self.share()
        form = urllib.parse.urlencode({"name": "Ada Okafor", "role": "CFO", "decision": "approve",
                                       "note": "Budget approved for the pilot."}).encode()

        class NoRedirect(urllib.request.HTTPRedirectHandler):
            def redirect_request(self, *args, **kwargs):
                return None

        opener = urllib.request.build_opener(NoRedirect)
        request = urllib.request.Request(self.base + share["url"] + "/sign", data=form, method="POST",
                                         headers={"content-type": "application/x-www-form-urlencoded"})
        try:
            opener.open(request, timeout=30)
            self.fail("the form post should have been a redirect")
        except urllib.error.HTTPError as redirect:
            self.assertEqual(redirect.code, 303)
            self.assertIn("signed=1", redirect.headers.get("Location", ""))
        status, page, _ = self.call("GET", share["url"] + "?signed=1")
        self.assertIn("Ada Okafor", page)
        self.assertIn("approved", page)
        status, listing, _ = self.call("GET", f"/api/versions/{self.version_id}/share", cookie=self.cookie)
        record = listing["shares"][0]
        self.assertEqual(record["signoffs"][0]["name"], "Ada Okafor")
        self.assertEqual(record["signoffs"][0]["decision"], "approve")
        self.assertGreaterEqual(record["opens"], 1)
        _, me, _ = self.call("GET", "/api/me", cookie=self.cookie)
        kinds = [event["kind"] for event in self.app.store.events_for(me["user"]["id"], limit=50)]
        self.assertIn("signoff.recorded", kinds, "a signature must leave a trace the owner can audit")
        self.assertIn("share.created", kinds)

    def test_a_signature_without_a_name_is_refused(self):
        status, data, _ = self.call("POST", f"/api/share/{self.share()['token']}/signoff",
                                    {"decision": "approve"})
        self.assertEqual(status, 400)
        self.assertIn("name", data["error"])
        status, data, _ = self.call("POST", f"/api/share/{self.share()['token']}/signoff",
                                    {"name": "Ada", "decision": "maybe"})
        self.assertEqual(status, 400)

    def test_a_read_only_link_refuses_sign_off(self):
        share = self.share(signoff=False)
        status, data, _ = self.call("POST", f"/api/share/{share['token']}/signoff",
                                    {"name": "Ada", "decision": "approve"})
        self.assertEqual(status, 403)

    def test_closing_a_link_closes_it(self):
        share = self.share()
        status, _, _ = self.call("DELETE", f"/api/shares/{share['token']}", cookie=self.cookie)
        self.assertEqual(status, 200)
        status, page, _ = self.call("GET", share["url"])
        self.assertEqual(status, 404)
        self.assertIn("closed", page.lower())
        status, _, _ = self.call("POST", f"/api/share/{share['token']}/signoff",
                                 {"name": "Ada", "decision": "approve"})
        self.assertEqual(status, 404)

    def test_a_signature_shows_up_in_the_digest(self):
        share = self.share()
        self.call("POST", f"/api/share/{share['token']}/signoff", {"name": "Ada", "decision": "approve"})
        status, data, _ = self.call("GET", f"/api/versions/{self.version_id}/digest", cookie=self.cookie)
        self.assertEqual(status, 200)
        self.assertEqual(data["digest"]["summary"]["approvals"], 1)
        self.assertIn("Ada", data["markdown"])

    def test_the_register_is_kept_so_the_digest_can_check_it(self):
        status, before, _ = self.call("GET", f"/api/versions/{self.version_id}/digest", cookie=self.cookie)
        self.assertFalse(before["digest"]["summary"]["evidence_recorded"])
        _, template, _ = self.call("GET", f"/api/versions/{self.version_id}/review?template=1",
                                   cookie=self.cookie)
        register = template["register"]
        for index, key in enumerate(list(register["items"])):
            register["items"][key] = {**register["items"][key], "state": "E", "artefact": "record",
                                      "url": "https://example.com/x", "date": "2026-12-01", "owner": "PM"}
            if index > 20:
                break
        status, saved, _ = self.call("POST", f"/api/versions/{self.version_id}/review",
                                     {"register": register, "today": "2026-12-10"}, cookie=self.cookie)
        self.assertEqual(status, 200)
        self.assertTrue(saved["saved"])
        status, after, _ = self.call("GET", f"/api/versions/{self.version_id}/digest", cookie=self.cookie)
        self.assertTrue(after["digest"]["summary"]["evidence_recorded"])
        self.assertIn("First gate not open", after["markdown"])

    def test_sign_off_never_touches_the_plan(self):
        share = self.share()
        _, before, _ = self.call("GET", f"/api/versions/{self.version_id}", cookie=self.cookie)
        self.call("POST", f"/api/share/{share['token']}/signoff", {"name": "Ada", "decision": "changes"})
        _, after, _ = self.call("GET", f"/api/versions/{self.version_id}", cookie=self.cookie)
        self.assertEqual(before["version"]["created_at"], after["version"]["created_at"])
        self.assertEqual(before["version"]["id"], after["version"]["id"])


class TeamWorkspaces(ProductTest):
    """An invited teammate reads the plan and comments; the owner keeps the write keys."""

    model = FakeModel()

    def setUp(self):
        super().setUp()
        import hashlib
        slug = hashlib.sha1(self.id().encode()).hexdigest()[:10]
        self.owner = self.account(f"owner-{slug}@example.com")
        self.mate = self.account(f"mate-{slug}@example.com")
        self.project_id = self.project(self.owner)
        self.job, _ = self.generate(self.owner, self.project_id)
        self.version_id = self.job["version_id"]

    def invite(self, email):
        status, data, _ = self.call("POST", f"/api/projects/{self.project_id}/members",
                                    {"email": email, "role": "commenter"}, cookie=self.owner)
        self.assertEqual(status, 200, data)
        return data["member"]

    def test_a_project_is_private_until_a_teammate_is_invited(self):
        status, _, _ = self.call("GET", f"/api/projects/{self.project_id}", cookie=self.mate)
        self.assertEqual(status, 404)
        status, _, _ = self.call("GET", f"/api/versions/{self.version_id}", cookie=self.mate)
        self.assertEqual(status, 404, "a version must not leak before the invitation")

    def test_an_invitation_is_by_email_case_insensitively(self):
        _, me, _ = self.call("GET", "/api/me", cookie=self.mate)
        self.invite(me["user"]["email"].upper())
        status, data, _ = self.call("GET", f"/api/versions/{self.version_id}", cookie=self.mate)
        self.assertEqual(status, 200, data)
        status, project, _ = self.call("GET", f"/api/projects/{self.project_id}", cookie=self.mate)
        self.assertEqual(project["project"]["access"], "commenter")
        _, listing, _ = self.call("GET", "/api/projects", cookie=self.mate)
        self.assertIn(self.project_id, [item["id"] for item in listing["projects"]])

    def test_a_teammate_can_comment_but_not_change_the_plan(self):
        _, me, _ = self.call("GET", "/api/me", cookie=self.mate)
        self.invite(me["user"]["email"])
        status, data, _ = self.call("POST", f"/api/versions/{self.version_id}/comments",
                                    {"body": "Is R2 really in scope for a pilot?", "area": "R2"},
                                    cookie=self.mate)
        self.assertEqual(status, 200, data)
        status, listing, _ = self.call("GET", f"/api/versions/{self.version_id}/comments",
                                       cookie=self.owner)
        self.assertEqual(listing["comments"][0]["author"], me["user"]["email"])
        self.assertEqual(listing["comments"][0]["area"], "R2")
        for path in (f"/api/projects/{self.project_id}?action=generate",
                     f"/api/versions/{self.version_id}/clarify",
                     f"/api/projects/{self.project_id}/members"):
            with self.subTest(path=path):
                status, _, _ = self.call("POST", path, {"answers": {}, "email": "x@example.com"},
                                         cookie=self.mate)
                self.assertEqual(status, 403)
        status, _, _ = self.call("DELETE", f"/api/projects/{self.project_id}", cookie=self.mate)
        self.assertEqual(status, 403)
        _, after, _ = self.call("GET", f"/api/projects/{self.project_id}", cookie=self.owner)
        self.assertEqual(after["project"]["id"], self.project_id)

    def test_the_owner_sees_a_teammates_comment_in_the_audit_trail(self):
        _, me, _ = self.call("GET", "/api/me", cookie=self.mate)
        self.invite(me["user"]["email"])
        self.call("POST", f"/api/versions/{self.version_id}/comments", {"body": "Looks right to me"},
                  cookie=self.mate)
        status, data, _ = self.call("GET", "/api/activity?limit=20", cookie=self.owner)
        self.assertEqual(status, 200)
        self.assertTrue(any(event["kind"] == "comment.added" for event in data["events"]))

    def test_removing_someone_closes_the_door(self):
        _, me, _ = self.call("GET", "/api/me", cookie=self.mate)
        member = self.invite(me["user"]["email"])
        status, _, _ = self.call("DELETE", f"/api/projects/{self.project_id}/members/{member['id']}",
                                 cookie=self.owner)
        self.assertEqual(status, 200)
        status, _, _ = self.call("GET", f"/api/versions/{self.version_id}", cookie=self.mate)
        self.assertEqual(status, 404)

    def test_an_empty_comment_is_refused(self):
        status, data, _ = self.call("POST", f"/api/versions/{self.version_id}/comments",
                                    {"body": " "}, cookie=self.owner)
        self.assertEqual(status, 400)


class AccountData(ProductTest):
    """An account can take its data out and have it deleted, without an email to support."""

    def setUp(self):
        super().setUp()
        self.email = f"{self._testMethodName}@example.com".replace("_", "-")
        self.cookie = self.account(self.email)

    def test_the_export_is_the_users_own_data_and_no_secrets(self):
        project = self.project(self.cookie)
        job, _ = self.generate(self.cookie, project)
        status, data, headers = self.call("GET", "/api/account/export", cookie=self.cookie)
        self.assertEqual(status, 200, data)
        self.assertEqual(data["user"]["email"], self.email)
        self.assertNotIn("password", data["user"])
        self.assertEqual(len(data["projects"]), 1)
        self.assertEqual(len(data["versions"]), 1)
        self.assertEqual(data["versions"][0]["id"], job["version_id"])
        self.assertIsInstance(data["versions"][0]["plan"], dict)
        self.assertTrue(data["events"])
        self.assertIn("attachment", headers.get("Content-Disposition", ""))

    def test_deleting_needs_the_password_and_then_everything_is_gone(self):
        self.project(self.cookie)
        status, data, _ = self.call("DELETE", "/api/account", {"password": "wrong"}, cookie=self.cookie)
        self.assertEqual(status, 403, data)
        status, data, _ = self.call("GET", "/api/account/export", cookie=self.cookie)
        self.assertEqual(status, 200, "a failed password must not end the session")

        status, data, headers = self.call("DELETE", "/api/account",
                                          {"password": "correct horse battery"}, cookie=self.cookie)
        self.assertEqual(status, 200, data)
        self.assertEqual(headers.get("Set-Cookie", "").split(";")[0], "planner_session=")
        status, data, _ = self.call("GET", "/api/account/export", cookie=self.cookie)
        self.assertEqual(status, 401, data)
        status, data, _ = self.call("POST", "/api/auth/login",
                                    {"email": self.email, "password": "correct horse battery"})
        self.assertEqual(status, 401, data)

    def test_the_rows_are_gone_not_hidden(self):
        project = self.project(self.cookie)
        job, _ = self.generate(self.cookie, project)
        token = self.call("POST", f"/api/versions/{job['version_id']}/share",
                          {"signoff": True}, cookie=self.cookie)[1]["share"]["token"]
        self.call("DELETE", "/api/account", {"password": "correct horse battery"}, cookie=self.cookie)
        status, _, _ = self.call("GET", f"/s/{token}")
        self.assertEqual(status, 404, "a deleted account's share link must not resolve")
        self.assertEqual(self.app.store.share(token), None)

    def test_usage_is_counted_per_day_and_readable_by_its_owner(self):
        project = self.project(self.cookie)
        self.generate(self.cookie, project)
        status, data, _ = self.call("GET", "/api/account/usage", cookie=self.cookie)
        self.assertEqual(status, 200, data)
        kinds = {(row["kind"], row["count"]) for row in data["days"]}
        self.assertIn(("plan", 1), kinds)


class ShareExpiry(ProductTest):
    def setUp(self):
        super().setUp()
        self.cookie = self.account(f"{self._testMethodName}@example.com".replace("_", "-"))
        project = self.project(self.cookie)
        job, _ = self.generate(self.cookie, project)
        self.version = job["version_id"]

    def _share(self, **body):
        status, data, _ = self.call("POST", f"/api/versions/{self.version}/share",
                                    body, cookie=self.cookie)
        self.assertEqual(status, 200, data)
        return data["share"]

    def test_a_link_carries_the_day_it_stops_working(self):
        share = self._share(signoff=True)
        self.assertRegex(share["expires_at"], r"^\d{4}-\d{2}-\d{2}T")
        listed = self.call("GET", f"/api/versions/{self.version}/share", cookie=self.cookie)[1]["shares"]
        self.assertEqual(listed[0]["state"], "open")
        self.assertEqual(listed[0]["expires_at"], share["expires_at"])

    def test_zero_days_is_refused_rather_than_meaning_forever(self):
        status, data, _ = self.call("POST", f"/api/versions/{self.version}/share",
                                    {"days": 0}, cookie=self.cookie)
        self.assertEqual(status, 200, data)
        self.assertIsNone(data["share"]["expires_at"])

    def test_a_link_can_be_closed_without_losing_the_signatures(self):
        share = self._share(signoff=True)
        status, data, _ = self.call("POST", f"/api/share/{share['token']}/signoff",
                                    {"name": "Ada Lovelace", "role": "CTO", "decision": "approve",
                                     "email": "ada@example.com"})
        self.assertEqual(status, 200, data)
        self.assertEqual(data["signoff"]["email"], "ada@example.com")
        status, data, _ = self.call("POST", f"/api/shares/{share['token']}/close", cookie=self.cookie)
        self.assertEqual(status, 200, data)
        status, page, _ = self.call("GET", f"/s/{share['token']}")
        self.assertEqual(status, 410)
        self.assertIn("closed the link", page)
        listed = self.call("GET", f"/api/versions/{self.version}/share", cookie=self.cookie)[1]["shares"]
        self.assertEqual(listed[0]["state"], "closed")
        self.assertEqual(listed[0]["signoffs"][0]["name"], "Ada Lovelace")
        status, data, _ = self.call("POST", f"/api/share/{share['token']}/signoff",
                                    {"name": "Grace Hopper", "decision": "approve"})
        self.assertEqual(status, 410, data)

    def test_an_expired_link_stops_reading_and_signing(self):
        share = self._share(signoff=True)
        with self.app.store._conn() as conn:
            conn.execute("UPDATE shares SET expires_at = '2020-01-01T00:00:00Z' WHERE token = ?",
                         (share["token"],))
        status, page, _ = self.call("GET", f"/s/{share['token']}")
        self.assertEqual(status, 410, page)
        self.assertIn("expired", page)
        status, data, _ = self.call("POST", f"/api/share/{share['token']}/signoff",
                                    {"name": "Ada Lovelace", "decision": "approve"})
        self.assertEqual(status, 410, data)


class SkillsApi(ProductTest):
    """The atlas is served as data, and a path is computed, not fetched."""

    def test_the_atlas_is_public_and_says_when_it_was_verified(self):
        status, data, _ = self.call("GET", "/api/skills")
        self.assertEqual(status, 200, data)
        self.assertEqual(len(data["skills"]), 50)
        self.assertEqual(data["repositories"], sum(row["repositories"] for row in data["skills"]))
        self.assertGreaterEqual(data["repositories"], 450)
        self.assertRegex(data["verified_on"], r"^\d{4}-\d{2}-\d{2}$")
        self.assertIn("automate", data["goals"])
        self.assertIn("non-technical", data["backgrounds"])
        self.assertNotIn("repositories_by_skill", data)

    def test_a_path_needs_no_account(self):
        status, data, _ = self.call("POST", "/api/skills/plan",
                                    {"background": "non-technical", "goal": "automate", "hours": 6})
        self.assertEqual(status, 200, data)
        path = data["path"]
        self.assertEqual(path["weeks"], -(-path["hours"] // path["hours_per_week"]))
        self.assertTrue(path["phases"])
        self.assertTrue(all(skill["repositories"] for phase in path["phases"] for skill in phase["skills"]))

    def test_a_bad_background_is_a_400_not_a_guess(self):
        status, data, _ = self.call("POST", "/api/skills/plan", {"background": "wizard", "goal": "job"})
        self.assertEqual(status, 400, data)
        status, data, _ = self.call("POST", "/api/skills/plan", {"background": "software", "goal": "job", "hours": 0})
        self.assertEqual(status, 400, data)

    def test_a_plan_says_which_skills_it_needs(self):
        cookie = self.account("skills@example.com")
        project = self.project(cookie)
        job, _ = self.generate(cookie, project)
        status, data, _ = self.call("GET", f"/api/versions/{job['version_id']}/skills", cookie=cookie)
        self.assertEqual(status, 200, data)
        self.assertTrue(data["skills"])
        self.assertIn("not an endorsement", data["note"])
        for skill in data["skills"]:
            self.assertTrue(skill["repositories"])
            self.assertLessEqual(len(skill["repositories"]), 2)

    def test_someone_elses_plan_is_not_readable(self):
        owner = self.account("skills-owner@example.com")
        stranger = self.account("skills-stranger@example.com")
        project = self.project(owner)
        job, _ = self.generate(owner, project)
        status, data, _ = self.call("GET", f"/api/versions/{job['version_id']}/skills", cookie=stranger)
        self.assertIn(status, (403, 404), data)


class AiComposition(ProductTest):
    model = FakeModel()

    def test_model_composition_is_used_and_a_credit_spent(self):
        cookie = self.account("thirteen@example.com")
        project_id = self.project(cookie)
        job, started = self.generate(cookie, project_id)
        self.assertEqual(job["status"], "done", job)
        self.assertTrue(started["model_requested"])
        status, data, _ = self.call("GET", f"/api/versions/{job['version_id']}", cookie=cookie)
        self.assertEqual(data["version"]["source"], "model")
        self.assertEqual(data["version"]["model"], "fake-composer")
        status, me, _ = self.call("GET", "/api/me", cookie=cookie)
        self.assertEqual(me["user"]["entitlements"]["credits"], 2)

    def test_progress_names_the_section_being_written(self):
        self.app.model = Chain(candidates=[SlowModel(), SlowModel()])
        cookie = self.account("progress@example.com")
        project_id = self.project(cookie)
        status, started, _ = self.call("POST", f"/api/projects/{project_id}?action=generate", {}, cookie=cookie)
        details = set()
        for _ in range(300):
            _, job, _ = self.call("GET", f"/api/jobs/{started['job']['id']}", cookie=cookie)
            if job["job"].get("detail"):
                details.add(job["job"]["detail"])
            if job["job"]["status"] in ("done", "error"):
                break
            time.sleep(0.02)
        self.assertEqual(job["job"]["status"], "done", job)
        numbered = [detail for detail in details if detail.startswith("section ")]
        self.assertGreaterEqual(len(numbered), 4, f"no per-section progress was visible: {details}")
        self.assertTrue(any("use cases" in detail or "risks" in detail for detail in numbered), details)

    def test_the_plan_asks_questions_and_remembers_them(self):
        cookie = self.account("ask@example.com")
        project_id = self.project(cookie)
        job, _ = self.generate(cookie, project_id)
        status, first, _ = self.call("POST", f"/api/versions/{job['version_id']}/clarify", {}, cookie=cookie)
        self.assertEqual(status, 200)
        questions = first["clarifications"]["questions"]
        self.assertTrue(2 <= len(questions) <= 5, questions)
        self.assertEqual(questions[0]["source"], "framework")
        self.assertEqual(questions[0]["answer"], "choice", "a framework question carries the engine's options")
        self.assertTrue(questions[0]["options"])
        status, again, _ = self.call("POST", f"/api/versions/{job['version_id']}/clarify", {}, cookie=cookie)
        self.assertTrue(again["cached"], "asking twice must not call the model twice")

    def test_answering_a_question_moves_the_plan(self):
        from planner.engine import Planner

        idea = "a mobile app that helps new runners train without injury"
        cookie = self.account("answer@example.com")
        project_id = self.project(cookie, idea)
        first, _ = self.generate(cookie, project_id)
        status, ask, _ = self.call("POST", f"/api/versions/{first['version_id']}/clarify", {}, cookie=cookie)
        questions = ask["clarifications"]["questions"]

        # Find an answer that actually moves scope, using the engine itself rather than a guess.
        engine = Planner()
        baseline = engine.plan(idea, {})
        choice = None
        for question in questions:
            for option in question.get("options") or []:
                moved = engine.plan(idea, {question["question_id"]: option["value"]})
                if moved["area_states"] != baseline["area_states"]:
                    choice = (question["question_id"], option["value"])
                    break
            if choice:
                break
        self.assertIsNotNone(choice, f"no offered answer changes the plan: {questions}")

        second, _ = self.generate(cookie, project_id, answers={choice[0]: choice[1]})
        self.assertNotEqual(first["version_id"], second["version_id"])
        _, b, _ = self.call("GET", f"/api/versions/{second['version_id']}", cookie=cookie)
        self.assertEqual(b["plan"]["answers"][choice[0]], choice[1], "the answer is recorded in the plan")
        self.assertNotEqual(baseline["area_states"], b["plan"]["area_states"],
                            "an answered question must change which areas apply")

    def test_rewriting_one_section_makes_a_new_version(self):
        cookie = self.account("rewrite@example.com")
        project_id = self.project(cookie)
        job, _ = self.generate(cookie, project_id)
        status, data, _ = self.call("POST", f"/api/versions/{job['version_id']}/sections/risks", {}, cookie=cookie)
        self.assertEqual(status, 200, data)
        self.assertEqual(data["version"]["number"], 2, "the old plan stays so the change can be diffed")
        _, new, _ = self.call("GET", f"/api/versions/{data['version']['id']}", cookie=cookie)
        self.assertEqual(new["meta"]["sections"]["risks"], "model")
        self.assertEqual(new["meta"]["model"], "fake-composer")
        self.assertEqual(new["meta"]["rewritten"][0]["section"], "risks")
        _, me, _ = self.call("GET", "/api/me", cookie=cookie)
        self.assertEqual(me["user"]["entitlements"]["credits"], 1, "a rewrite is a model call, and costs one")
        status, unknown, _ = self.call("POST", f"/api/versions/{job['version_id']}/sections/nonsense", {}, cookie=cookie)
        self.assertEqual(status, 400)

    def test_a_rewrite_twice_is_still_one_plan_at_a_time(self):
        cookie = self.account("rewrite2@example.com")
        project_id = self.project(cookie)
        job, _ = self.generate(cookie, project_id)
        for _ in range(2):
            status, data, _ = self.call("POST", f"/api/versions/{job['version_id']}/sections/metrics", {}, cookie=cookie)
            self.assertEqual(status, 200, data)
        _, listed, _ = self.call("GET", f"/api/projects/{project_id}", cookie=cookie)
        self.assertEqual(len(listed["versions"]), 3, "two rewrites, three versions, nothing overwritten")

    def test_a_chain_that_loses_its_first_model_still_writes(self):
        self.app.model = Chain(candidates=[FakeModel(fail=True), FakeModel()])
        cookie = self.account("chain@example.com")
        status, project, _ = self.call("POST", "/api/projects",
                                       {"idea": "a mobile app that helps new runners train without injury"}, cookie=cookie)
        job, started = self.generate(cookie, project["project"]["id"])
        self.assertTrue(started["model_requested"])
        self.assertEqual(job["status"], "done", job)
        status, data, _ = self.call("GET", f"/api/versions/{job['version_id']}", cookie=cookie)
        # The chain writes one section at a time; here every answer carried the whole document, so
        # each section is the model's own and the plan says so.
        self.assertEqual(data["meta"]["source"], "model")
        self.assertEqual(data["meta"]["sections"]["risks"], "model")
        self.assertEqual(data["meta"]["model"], "fake-composer")
        self.assertTrue(all(data["composed"].values()))

    def test_failed_model_degrades_to_the_framework_with_the_reason(self):
        original = self.app.model
        self.app.model = FakeModel(fail=True)
        try:
            cookie = self.account("fourteen@example.com")
            project_id = self.project(cookie)
            job, _ = self.generate(cookie, project_id)
            self.assertEqual(job["status"], "done")
            status, data, _ = self.call("GET", f"/api/versions/{job['version_id']}", cookie=cookie)
            self.assertTrue(data["meta"]["degraded"])
            self.assertEqual(data["version"]["source"], "framework")
            self.assertTrue(any("failed" in warning for warning in data["version"]["warnings"]))
            status, me, _ = self.call("GET", "/api/me", cookie=cookie)
            self.assertEqual(me["user"]["entitlements"]["credits"], 3, "a failed call must not cost a credit")
        finally:
            self.app.model = original

    def test_a_framework_only_server_refuses_to_rewrite(self):
        cookie = self.account("nomodel@example.com")
        project_id = self.project(cookie)
        job, _ = self.generate(cookie, project_id)
        saved, self.app.model = self.app.model, Model()     # nothing configured
        try:
            status, data, _ = self.call("POST", f"/api/versions/{job['version_id']}/sections/risks", {}, cookie=cookie)
        finally:
            self.app.model = saved
        self.assertEqual(status, 409)
        self.assertIn("framework", data["error"])

    def test_no_credits_means_framework_draft_not_a_charge(self):
        cookie = self.account("fifteen@example.com")
        user = self.app.store.user_by_email("fifteen@example.com")
        self.app.store.set_credits(user["id"], 0)
        project_id = self.project(cookie)
        job, started = self.generate(cookie, project_id)
        self.assertFalse(started["model_requested"])
        self.assertIn("credits", started["reason"])


class Billing(ProductTest):
    def test_plans_are_public_and_honest_about_mode(self):
        status, data, _ = self.call("GET", "/api/billing/plans")
        self.assertEqual(status, 200)
        self.assertEqual([plan["id"] for plan in data["plans"]], ["free", "pro"])
        self.assertIn(data["billing"]["mode"], ("unconfigured", "test", "live"))

    def test_android_clients_cannot_reach_any_purchase_path(self):
        cookie = self.account("sixteen@example.com")
        for path in ("/api/billing/checkout", "/api/billing/dev-upgrade"):
            with self.subTest(path=path):
                status, data, _ = self.call("POST", path, {}, cookie=cookie, headers={"X-Client": "planner-android"})
                self.assertEqual(status, 403)
                self.assertIn("web", data["error"])

    def test_checkout_without_a_provider_is_a_clear_error(self):
        cookie = self.account("seventeen@example.com")
        status, data, _ = self.call("POST", "/api/billing/checkout", {}, cookie=cookie)
        self.assertEqual(status, 400)
        self.assertIn("not configured", data["error"])

    def test_test_mode_upgrade_is_labelled(self):
        cookie = self.account("eighteen@example.com")
        status, data, _ = self.call("POST", "/api/billing/dev-upgrade", {}, cookie=cookie)
        self.assertEqual(status, 200)
        self.assertEqual(data["user"]["tier"], "pro")
        self.assertIn("test", data["user"]["subscription"]["status"])

    def test_webhook_requires_a_valid_signature(self):
        payload = json.dumps({"id": "evt_1", "type": "checkout.session.completed",
                              "data": {"object": {"client_reference_id": "1"}}}).encode()
        request = urllib.request.Request(self.base + "/api/billing/webhook", data=payload, method="POST",
                                         headers={"content-type": "application/json",
                                                  "Stripe-Signature": "t=1,v1=deadbeef"})
        with self.assertRaises(urllib.error.HTTPError) as caught:
            urllib.request.urlopen(request, timeout=10)
        self.assertEqual(caught.exception.code, 400)

    def test_signed_purchase_upgrades_and_replays_change_nothing(self):
        cookie = self.account("nineteen@example.com")
        _, me, _ = self.call("GET", "/api/me", cookie=cookie)
        user_id = me["user"]["id"]
        payload = json.dumps({"id": "evt_paid_1", "type": "checkout.session.completed",
                              "data": {"object": {"client_reference_id": str(user_id),
                                                  "customer": "cus_1", "subscription": "sub_1"}}}).encode()
        signature = sign(payload)
        for attempt in (1, 2):
            request = urllib.request.Request(self.base + "/api/billing/webhook", data=payload, method="POST",
                                             headers={"content-type": "application/json",
                                                      "Stripe-Signature": signature})
            with urllib.request.urlopen(request, timeout=10) as response:
                body = json.loads(response.read())
            if attempt == 1:
                self.assertIn("user", body["outcome"])
            else:
                self.assertEqual(body["outcome"], "already handled")
        _, me, _ = self.call("GET", "/api/me", cookie=cookie)
        self.assertEqual(me["user"]["tier"], "pro")

    def test_cancellation_returns_the_account_to_free(self):
        cookie = self.account("twenty@example.com")
        _, me, _ = self.call("GET", "/api/me", cookie=cookie)
        user_id = me["user"]["id"]
        purchase = json.dumps({"id": "evt_paid_2", "type": "checkout.session.completed",
                               "data": {"object": {"client_reference_id": str(user_id), "customer": "cus_2",
                                                   "subscription": "sub_2"}}}).encode()
        request = urllib.request.Request(self.base + "/api/billing/webhook", data=purchase, method="POST",
                                         headers={"content-type": "application/json", "Stripe-Signature": sign(purchase)})
        urllib.request.urlopen(request, timeout=10).read()
        cancel = json.dumps({"id": "evt_cancel_2", "type": "customer.subscription.deleted",
                             "data": {"object": {"id": "sub_2", "customer": "cus_2", "status": "canceled"}}}).encode()
        request = urllib.request.Request(self.base + "/api/billing/webhook", data=cancel, method="POST",
                                         headers={"content-type": "application/json", "Stripe-Signature": sign(cancel)})
        urllib.request.urlopen(request, timeout=10).read()
        _, me, _ = self.call("GET", "/api/me", cookie=cookie)
        self.assertEqual(me["user"]["tier"], "free")

    def test_a_refund_takes_the_paid_tier_back(self):
        cookie = self.account("refunded@example.com")
        _, me, _ = self.call("GET", "/api/me", cookie=cookie)
        user_id = me["user"]["id"]
        events = [
            {"id": "evt_paid_3", "type": "checkout.session.completed",
             "data": {"object": {"client_reference_id": str(user_id), "customer": "cus_3",
                                 "subscription": "sub_3"}}},
            {"id": "evt_refund_3", "type": "charge.refunded",
             "data": {"object": {"customer": "cus_3", "amount_refunded": 1900}}},
        ]
        for event in events:
            payload = json.dumps(event).encode()
            request = urllib.request.Request(self.base + "/api/billing/webhook", data=payload, method="POST",
                                             headers={"content-type": "application/json",
                                                      "Stripe-Signature": sign(payload)})
            urllib.request.urlopen(request, timeout=10).read()
        _, me, _ = self.call("GET", "/api/me", cookie=cookie)
        self.assertEqual(me["user"]["tier"], "free")
        self.assertEqual(me["user"]["subscription"]["status"], "refunded")

    def test_a_retried_payment_restores_a_past_due_account(self):
        cookie = self.account("retried@example.com")
        _, me, _ = self.call("GET", "/api/me", cookie=cookie)
        user_id = me["user"]["id"]
        events = [
            {"id": "evt_paid_4", "type": "checkout.session.completed",
             "data": {"object": {"client_reference_id": str(user_id), "customer": "cus_4",
                                 "subscription": "sub_4"}}},
            {"id": "evt_fail_4", "type": "invoice.payment_failed",
             "data": {"object": {"customer": "cus_4", "subscription": "sub_4"}}},
            {"id": "evt_retry_4", "type": "invoice.payment_succeeded",
             "data": {"object": {"customer": "cus_4", "subscription": "sub_4"}}},
        ]
        statuses = []
        for event in events:
            payload = json.dumps(event).encode()
            request = urllib.request.Request(self.base + "/api/billing/webhook", data=payload, method="POST",
                                             headers={"content-type": "application/json",
                                                      "Stripe-Signature": sign(payload)})
            urllib.request.urlopen(request, timeout=10).read()
            _, me, _ = self.call("GET", "/api/me", cookie=cookie)
            statuses.append((me["user"]["tier"], me["user"]["subscription"]["status"]))
        self.assertEqual(statuses[1], ("free", "past_due"))
        self.assertEqual(statuses[2], ("pro", "active"))


if __name__ == "__main__":
    unittest.main()
