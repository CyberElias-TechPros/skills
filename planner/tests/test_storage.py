"""The database file is a promise: an older one opens, and nothing in it is lost."""
import os
import sqlite3
import tempfile
import unittest

from planner.product import billing
from planner.product.db import SCHEMA_VERSION, Store


class MigrationTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.path = os.path.join(self.dir, "old.db")

    def _v1_file(self):
        """A file as the product wrote it before share links had an expiry."""
        conn = sqlite3.connect(self.path)
        conn.executescript("""
            CREATE TABLE users (id INTEGER PRIMARY KEY AUTOINCREMENT, email TEXT NOT NULL UNIQUE,
                password TEXT NOT NULL, created_at TEXT NOT NULL, tier TEXT NOT NULL DEFAULT 'free',
                credits INTEGER NOT NULL DEFAULT 3, stripe_customer TEXT, stripe_subscription TEXT,
                subscription_status TEXT, current_period_end TEXT);
            CREATE TABLE shares (token TEXT PRIMARY KEY, version_id TEXT NOT NULL, user_id INTEGER NOT NULL,
                label TEXT NOT NULL DEFAULT '', signoff INTEGER NOT NULL DEFAULT 0,
                revoked INTEGER NOT NULL DEFAULT 0, opens INTEGER NOT NULL DEFAULT 0,
                created_at TEXT NOT NULL, last_opened_at TEXT);
            CREATE TABLE signoffs (id TEXT PRIMARY KEY, token TEXT NOT NULL, version_id TEXT NOT NULL,
                name TEXT NOT NULL, role TEXT NOT NULL DEFAULT '', decision TEXT NOT NULL,
                note TEXT NOT NULL DEFAULT '', created_at TEXT NOT NULL, ip TEXT);
            INSERT INTO users (email, password, created_at) VALUES ('old@example.com', 'x', '2026-01-01T00:00:00Z');
            INSERT INTO shares (token, version_id, user_id, label, signoff, created_at)
                VALUES ('legacytoken1234567890abcd', 'v1', 1, 'legal', 1, '2026-01-01T00:00:00Z');
            INSERT INTO signoffs (id, token, version_id, name, decision, created_at)
                VALUES ('s1', 'legacytoken1234567890abcd', 'v1', 'Ada', 'approve', '2026-01-02T00:00:00Z');
        """)
        conn.commit()
        conn.close()

    def test_an_old_file_opens_and_keeps_its_rows(self):
        self._v1_file()
        store = Store(self.path)
        # The share joins its version; this legacy file has no projects, so read the row as it is.
        with sqlite3.connect(self.path) as conn:
            conn.row_factory = sqlite3.Row
            share = dict(conn.execute("SELECT * FROM shares WHERE token = ?",
                                      ("legacytoken1234567890abcd",)).fetchone())
        self.assertEqual(share["label"], "legal")
        self.assertIn("expires_at", share)
        self.assertIsNone(share["expires_at"], "an old link has no expiry; it is not given a fake one")
        self.assertEqual(store.share_state(share), "open")
        signoffs = store.signoffs_for("legacytoken1234567890abcd")
        self.assertEqual(signoffs[0]["name"], "Ada")
        self.assertIn("email", signoffs[0])
        with sqlite3.connect(self.path) as conn:
            self.assertEqual(conn.execute("PRAGMA user_version").fetchone()[0], SCHEMA_VERSION)

    def test_migrating_twice_is_harmless(self):
        self._v1_file()
        Store(self.path)
        Store(self.path)
        with sqlite3.connect(self.path) as conn:
            columns = [row[1] for row in conn.execute("PRAGMA table_info(shares)")]
        self.assertEqual(columns.count("expires_at"), 1)

    def test_a_new_file_is_already_current(self):
        store = Store(self.path)
        user = store.create_user("new@example.com", "x")
        store.bump_usage(user["id"], "plan")
        self.assertEqual(store.usage_days(user["id"]), [
            {"day": store.usage_days(user["id"])[0]["day"], "kind": "plan", "count": 1}])


class EnvironmentTest(unittest.TestCase):
    def tearDown(self):
        for key in ("PLANNER_ALLOW_DEV_BILLING", "PLANNER_ENV"):
            os.environ.pop(key, None)

    def test_dev_billing_is_refused_on_a_deployed_server(self):
        os.environ["PLANNER_ALLOW_DEV_BILLING"] = "1"
        os.environ["PLANNER_ENV"] = "production"
        with self.assertRaises(SystemExit) as caught:
            billing.guard_environment()
        self.assertIn("PLANNER_ALLOW_DEV_BILLING", str(caught.exception))

    def test_the_switch_is_allowed_where_it_is_meant(self):
        os.environ["PLANNER_ALLOW_DEV_BILLING"] = "1"
        os.environ["PLANNER_ENV"] = "dev"
        billing.guard_environment()
        os.environ.pop("PLANNER_ENV")
        billing.guard_environment()


if __name__ == "__main__":
    unittest.main()
