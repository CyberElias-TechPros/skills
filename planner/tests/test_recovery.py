"""Account recovery and the response headers around it.

A password-reset flow is the one feature where the failure mode is silent: the user cannot log in,
the endpoint says "ok", and nobody finds out until the support mail arrives. These tests drive the
whole path — request, mail, link, form, new password, old sessions dead — and assert the two rules
that keep it honest: the endpoint never says whether an account exists, and a token is used once.
"""
from __future__ import annotations

import email
import os
import re
import sqlite3
import tempfile
import unittest
from email import policy

from planner.product.db import Store
from planner.tests.test_product import ProductTest


class Recovery(ProductTest):
    outbox = ""

    @classmethod
    def setUpClass(cls):
        cls.outbox = tempfile.mkdtemp()
        os.environ["PLANNER_MAIL_DIR"] = cls.outbox
        os.environ.pop("PLANNER_SMTP_HOST", None)
        os.environ["PLANNER_MAIL_FROM"] = "no-reply@example.test"
        super().setUpClass()

    def setUp(self):
        super().setUp()
        for name in os.listdir(self.outbox):
            os.remove(os.path.join(self.outbox, name))

    def mails(self) -> list[str]:
        """Every message in the outbox, oldest first. Two mails can share a second."""
        names = sorted(os.listdir(self.outbox),
                       key=lambda name: os.path.getmtime(os.path.join(self.outbox, name)))
        bodies = []
        for name in names:
            with open(os.path.join(self.outbox, name), "rb") as handle:
                message = email.message_from_bytes(handle.read(), policy=policy.default)
            body = message.get_body(preferencelist=("plain",))
            bodies.append(str(body.get_content()) if body else "")
        return bodies

    def mail(self, index: int = -1) -> str:
        bodies = self.mails()
        self.assertTrue(bodies, "no mail was written to the outbox")
        return bodies[index]

    def token(self, kind: str = "reset") -> str:
        """The token as the recipient would see it: out of a link in a mail body."""
        pattern = re.compile(rf"/api/auth/{kind}\?token=([A-Za-z0-9_\-]+)")
        for body in reversed(self.mails()):
            match = pattern.search(body)
            if match:
                return match.group(1)
        self.fail(f"no {kind} link in any mail")

    # ------------------------------------------------------------------ the mail
    def test_registering_writes_a_verification_mail_and_says_whether_it_left(self):
        status, data, _ = self.call("POST", "/api/auth/register",
                                    {"email": "verify-me@example.test", "password": "correct horse battery"})
        self.assertEqual(status, 200, data)
        self.assertIn("verification_sent", data)
        self.assertFalse(data["verification_sent"], "the outbox is not a mail server")
        self.assertIn("/api/auth/verify?token=", self.mail())

    def test_the_link_confirms_the_address(self):
        self.account("confirm@example.test")
        token = self.token("verify")
        import urllib.request
        with urllib.request.urlopen(f"{self.base}/api/auth/verify?token={token}", timeout=10) as response:
            self.assertTrue(response.geturl().endswith("/?verified=1"), response.geturl())

        cookie = self.call("POST", "/api/auth/login",
                           {"email": "confirm@example.test", "password": "correct horse battery"})[2]
        cookie = cookie.get("Set-Cookie").split(";")[0]
        _, me, _ = self.call("GET", "/api/me", cookie=cookie)
        self.assertTrue(me["user"]["email_verified"])

    # ------------------------------------------------------------------ the reset
    def test_forgot_answers_the_same_way_whether_or_not_the_account_exists(self):
        self.account("known@example.test")
        for name in os.listdir(self.outbox):
            os.remove(os.path.join(self.outbox, name))
        status_known, body_known, _ = self.call("POST", "/api/auth/forgot", {"email": "known@example.test"})
        status_unknown, body_unknown, _ = self.call("POST", "/api/auth/forgot", {"email": "nobody@example.test"})
        self.assertEqual((status_known, body_known), (200, {"ok": True}))
        self.assertEqual((status_unknown, body_unknown), (200, {"ok": True}))
        self.assertEqual(len(os.listdir(self.outbox)), 1, "only a real account gets mail")

    def test_the_api_never_returns_the_reset_token(self):
        self.account("quiet@example.test")
        status, data, _ = self.call("POST", "/api/auth/forgot", {"email": "quiet@example.test"})
        self.assertEqual(status, 200)
        self.assertNotIn("token", str(data))
        self.assertNotIn("api/auth/reset", str(data))

    def test_a_new_password_ends_the_old_sessions_and_the_old_password(self):
        cookie = self.account("rotate@example.test")
        self.call("POST", "/api/auth/forgot", {"email": "rotate@example.test"})
        token = self.token()
        status, data, _ = self.call("POST", "/api/auth/reset",
                                    {"token": token, "password": "a much better password"})
        self.assertEqual(status, 200, data)
        status, _, _ = self.call("GET", "/api/me", cookie=cookie)
        self.assertEqual(status, 401, "the borrowed session must be dead")
        self.assertEqual(self.call("POST", "/api/auth/login",
                                   {"email": "rotate@example.test", "password": "correct horse battery"})[0], 401)
        self.assertEqual(self.call("POST", "/api/auth/login",
                                   {"email": "rotate@example.test", "password": "a much better password"})[0], 200)

    def test_a_token_works_once(self):
        self.account("once@example.test")
        self.call("POST", "/api/auth/forgot", {"email": "once@example.test"})
        token = self.token()
        self.assertEqual(self.call("POST", "/api/auth/reset",
                                   {"token": token, "password": "a much better password"})[0], 200)
        status, data, _ = self.call("POST", "/api/auth/reset",
                                    {"token": token, "password": "another password entirely"})
        self.assertEqual(status, 400, data)

    def test_an_expired_token_is_refused(self):
        user = self.app.store.user_by_email("once@example.test") or None
        if user is None:
            self.account("expired@example.test")
            user = self.app.store.user_by_email("expired@example.test")
        token = self.app.store.create_token(user["id"], "reset", -1)
        status, data, _ = self.call("POST", "/api/auth/reset", {"token": token, "password": "a much better password"})
        self.assertEqual(status, 400, data)

    def test_a_weak_password_is_refused_and_the_token_still_works(self):
        self.account("weak@example.test")
        self.call("POST", "/api/auth/forgot", {"email": "weak@example.test"})
        token = self.token()
        status, data, _ = self.call("POST", "/api/auth/reset", {"token": token, "password": "short"})
        self.assertEqual(status, 400, data)
        self.assertEqual(self.call("POST", "/api/auth/reset",
                                   {"token": token, "password": "long enough to count"})[0], 200)

    def test_the_link_opens_a_form_that_needs_no_javascript(self):
        self.account("form@example.test")
        self.call("POST", "/api/auth/forgot", {"email": "form@example.test"})
        token = self.token()
        status, page, _ = self.call("GET", f"/api/auth/reset?token={token}")
        self.assertEqual(status, 200)
        self.assertIn('method="post"', page)
        self.assertIn('action="/api/auth/reset"', page)
        self.assertNotIn("<script", page)
        status, _, _ = self.call("GET", "/api/auth/reset?token=not-a-token")
        self.assertEqual(status, 410)

    def test_reset_requests_are_rate_limited_per_address(self):
        for _ in range(10):
            self.assertEqual(self.call("POST", "/api/auth/forgot", {"email": "flood@example.test"})[0], 200)
        self.assertEqual(self.call("POST", "/api/auth/forgot", {"email": "flood@example.test"})[0], 429)


class Headers(ProductTest):
    def test_every_response_carries_the_security_headers(self):
        for path in ("/", "/app.js", "/api/health", "/api/config"):
            with self.subTest(path=path):
                _, headers = self.head(path)
                self.assertEqual(headers.get("x-content-type-options"), "nosniff")
                self.assertEqual(headers.get("x-frame-options"), "DENY")
                self.assertIn("frame-ancestors 'none'", headers.get("content-security-policy", ""))
                self.assertIn("script-src 'self'", headers.get("content-security-policy", ""))
                self.assertIn("geolocation=()", headers.get("permissions-policy", ""))
                self.assertNotIn("unsafe-eval", headers.get("content-security-policy", ""))
                self.assertNotIn("strict-transport-security", headers, "not over plain HTTP")

    def test_hsts_appears_only_when_the_proxy_says_https(self):
        _, headers = self.head("/api/health")
        self.assertNotIn("strict-transport-security", headers)
        status, _, proxied = self.call("GET", "/api/health", headers={"X-Forwarded-Proto": "https"})
        self.assertEqual(status, 200)
        self.assertIn("max-age=31536000", proxied.get("Strict-Transport-Security", ""))


class Migration(unittest.TestCase):
    def test_a_version_two_file_gains_recovery_without_losing_a_row(self):
        tmp = tempfile.mkdtemp()
        path = os.path.join(tmp, "old.db")
        connection = sqlite3.connect(path)
        connection.executescript(
            "CREATE TABLE users (id INTEGER PRIMARY KEY AUTOINCREMENT, email TEXT NOT NULL UNIQUE,"
            " password TEXT NOT NULL, created_at TEXT NOT NULL, tier TEXT NOT NULL DEFAULT 'free',"
            " credits INTEGER NOT NULL DEFAULT 3, stripe_customer TEXT, stripe_subscription TEXT,"
            " subscription_status TEXT, current_period_end TEXT);"
            "INSERT INTO users (email, password, created_at) VALUES ('old@example.test', 'x', '2026-01-01');"
            "PRAGMA user_version = 2;")
        connection.commit()
        connection.close()

        store = Store(path)
        user = store.user_by_email("old@example.test")
        self.assertIsNotNone(user)
        self.assertIn("email_verified_at", user)
        self.assertIsNone(user["email_verified_at"])
        token = store.create_token(user["id"], "reset", 60)
        self.assertIsNotNone(store.token_user("reset", token))
        store.set_password(user["id"], "new-hash")
        self.assertIsNone(store.token_user("reset", token + "x"))


if __name__ == "__main__":
    unittest.main()
