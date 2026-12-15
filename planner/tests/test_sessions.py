"""Sessions a person can see and end.

A stolen cookie is only recoverable if the account page can name the devices that hold one and close
the one that is not yours. These tests drive that: two logins, one listing, one revocation, and the
two rules that matter — a session id is not a token, and a user can only end their own sessions.
"""
from __future__ import annotations

import unittest

from planner.tests.test_product import ProductTest


class Sessions(ProductTest):
    def login(self, email: str, password: str = "correct horse battery") -> str:
        status, data, headers = self.call("POST", "/api/auth/login", {"email": email, "password": password})
        self.assertEqual(status, 200, data)
        return headers.get("Set-Cookie").split(";")[0]

    def sessions(self, cookie: str):
        status, data, _ = self.call("GET", "/api/account/sessions", cookie=cookie)
        self.assertEqual(status, 200, data)
        return data["sessions"]

    def test_the_account_lists_its_sessions_and_names_the_current_one(self):
        first = self.account("two-devices@example.test")
        self.login("two-devices@example.test")
        rows = self.sessions(first)
        self.assertEqual(len(rows), 2)
        self.assertEqual(sum(1 for row in rows if row["current"]), 1)
        self.assertTrue(all(len(row["id"]) == 16 for row in rows))
        self.assertTrue(all("token" not in row for row in rows), "a listing must not leak a token")
        self.assertTrue(all(row["agent"] for row in rows), "a device with no name cannot be judged")
        self.assertTrue(all(row["ip"] for row in rows))
        self.assertTrue(all(len(row["expires_at"]) >= 19 for row in rows), "an expiry a human cannot read")

    def test_a_session_can_be_signed_out_from_the_list(self):
        first = self.account("sign-out-other@example.test")
        second = self.login("sign-out-other@example.test")
        other = next(row for row in self.sessions(first) if not row["current"])
        status, data, _ = self.call("DELETE", f"/api/account/sessions/{other['id']}", cookie=first)
        self.assertEqual(status, 200, data)
        self.assertFalse(data["current"])
        status, _, _ = self.call("GET", "/api/me", cookie=second)
        self.assertEqual(status, 401, "the revoked session still works")
        status, _, _ = self.call("GET", "/api/me", cookie=first)
        self.assertEqual(status, 200, "revoking another device signed this one out")

    def test_ending_the_current_session_clears_the_cookie(self):
        cookie = self.account("sign-out-self@example.test")
        mine = next(row for row in self.sessions(cookie) if row["current"])
        status, data, headers = self.call("DELETE", f"/api/account/sessions/{mine['id']}", cookie=cookie)
        self.assertEqual(status, 200, data)
        self.assertTrue(data["current"])
        self.assertIn("Max-Age=0", headers.get("Set-Cookie", ""))
        status, _, _ = self.call("GET", "/api/me", cookie=cookie)
        self.assertEqual(status, 401)

    def test_signing_out_everywhere_else_keeps_the_caller(self):
        first = self.account("everywhere@example.test")
        self.login("everywhere@example.test")
        self.login("everywhere@example.test")
        status, data, _ = self.call("POST", "/api/account/sessions/revoke-others", {}, cookie=first)
        self.assertEqual(status, 200, data)
        self.assertEqual(data["revoked"], 2)
        self.assertEqual(len(self.sessions(first)), 1)

    def test_one_account_cannot_end_another_account_s_session(self):
        victim = self.account("victim@example.test")
        attacker = self.account("attacker@example.test")
        victim_session = self.sessions(victim)[0]["id"]
        status, data, _ = self.call("DELETE", f"/api/account/sessions/{victim_session}", cookie=attacker)
        self.assertEqual(status, 404, data)
        status, _, _ = self.call("GET", "/api/me", cookie=victim)
        self.assertEqual(status, 200, "the victim's session was ended by another account")

    def test_an_unknown_session_id_is_not_a_silent_success(self):
        cookie = self.account("unknown-session@example.test")
        status, data, _ = self.call("DELETE", "/api/account/sessions/" + "0" * 16, cookie=cookie)
        self.assertEqual(status, 404, data)
        status, _, _ = self.call("GET", "/api/me", cookie=cookie)
        self.assertEqual(status, 200)

    def test_the_listing_needs_an_account(self):
        status, data, _ = self.call("GET", "/api/account/sessions")
        self.assertEqual(status, 401, data)


if __name__ == "__main__":
    unittest.main()
