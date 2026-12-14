"""SQLite storage for the product: users, sessions, projects, plan versions, jobs, billing events.

One file, no server, no ORM. Every query is parameterised; every write happens inside a connection
that is opened and closed per operation, so the process can be restarted at any time.
"""
from __future__ import annotations

import contextlib
import hashlib
import json
import os
import secrets
from contextlib import contextmanager
import sqlite3
import time
import uuid
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional

SCHEMA_VERSION = 4

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT NOT NULL UNIQUE,
    password TEXT NOT NULL,
    created_at TEXT NOT NULL,
    tier TEXT NOT NULL DEFAULT 'free',
    credits INTEGER NOT NULL DEFAULT 3,
    stripe_customer TEXT,
    stripe_subscription TEXT,
    subscription_status TEXT,
    current_period_end TEXT,
    email_verified_at TEXT
);
CREATE TABLE IF NOT EXISTS sessions (
    token TEXT PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    created_at TEXT NOT NULL,
    expires_at TEXT NOT NULL,
    ip TEXT,
    agent TEXT
);
CREATE TABLE IF NOT EXISTS projects (
    id TEXT PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    idea TEXT NOT NULL,
    answers TEXT NOT NULL DEFAULT '{}',
    title TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS versions (
    id TEXT PRIMARY KEY,
    project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    number INTEGER NOT NULL,
    plan TEXT NOT NULL,
    composed TEXT NOT NULL,
    meta TEXT NOT NULL DEFAULT '{}',
    answers TEXT NOT NULL DEFAULT '{}',
    created_at TEXT NOT NULL,
    UNIQUE (project_id, number)
);
CREATE TABLE IF NOT EXISTS jobs (
    id TEXT PRIMARY KEY,
    user_id INTEGER NOT NULL,
    project_id TEXT NOT NULL,
    status TEXT NOT NULL,
    stage TEXT NOT NULL,
    detail TEXT,
    error TEXT,
    version_id TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    kind TEXT NOT NULL,
    detail TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS webhooks (
    id TEXT PRIMARY KEY,
    kind TEXT NOT NULL,
    payload TEXT NOT NULL,
    received_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS shares (
    token TEXT PRIMARY KEY,
    version_id TEXT NOT NULL REFERENCES versions(id) ON DELETE CASCADE,
    user_id INTEGER NOT NULL,
    label TEXT NOT NULL DEFAULT '',
    signoff INTEGER NOT NULL DEFAULT 0,
    revoked INTEGER NOT NULL DEFAULT 0,
    opens INTEGER NOT NULL DEFAULT 0,
    created_at TEXT NOT NULL,
    last_opened_at TEXT,
    expires_at TEXT,
    closed_at TEXT
);
CREATE TABLE IF NOT EXISTS signoffs (
    id TEXT PRIMARY KEY,
    token TEXT NOT NULL REFERENCES shares(token) ON DELETE CASCADE,
    version_id TEXT NOT NULL,
    name TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT '',
    decision TEXT NOT NULL,
    note TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    ip TEXT,
    email TEXT
);
CREATE TABLE IF NOT EXISTS members (
    id TEXT PRIMARY KEY,
    project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    email TEXT NOT NULL,
    role TEXT NOT NULL DEFAULT 'viewer',
    invited_by INTEGER NOT NULL,
    created_at TEXT NOT NULL,
    UNIQUE(project_id, email)
);
CREATE TABLE IF NOT EXISTS usage_days (
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    day TEXT NOT NULL,
    kind TEXT NOT NULL,
    count INTEGER NOT NULL DEFAULT 0,
    PRIMARY KEY (user_id, day, kind)
);
CREATE TABLE IF NOT EXISTS comments (
    id TEXT PRIMARY KEY,
    version_id TEXT NOT NULL REFERENCES versions(id) ON DELETE CASCADE,
    project_id TEXT NOT NULL,
    user_id INTEGER NOT NULL,
    author TEXT NOT NULL,
    body TEXT NOT NULL,
    area TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS tokens (
    token TEXT PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    kind TEXT NOT NULL,
    expires_at TEXT NOT NULL,
    used_at TEXT,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_sessions_user ON sessions(user_id);
CREATE TABLE IF NOT EXISTS rate_limits (
    key TEXT NOT NULL,
    stamp REAL NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_rate_key ON rate_limits(key, stamp);
CREATE INDEX IF NOT EXISTS idx_rate_stamp ON rate_limits(stamp);
CREATE INDEX IF NOT EXISTS idx_tokens_user ON tokens(user_id, kind);
CREATE INDEX IF NOT EXISTS idx_members_project ON members(project_id);
CREATE INDEX IF NOT EXISTS idx_comments_version ON comments(version_id, created_at);
CREATE INDEX IF NOT EXISTS idx_shares_version ON shares(version_id, created_at DESC);
CREATE INDEX IF NOT EXISTS idx_signoffs_token ON signoffs(token, created_at);
CREATE INDEX IF NOT EXISTS idx_projects_user ON projects(user_id, updated_at DESC);
CREATE INDEX IF NOT EXISTS idx_versions_project ON versions(project_id, number DESC);
CREATE INDEX IF NOT EXISTS idx_jobs_user ON jobs(user_id, created_at DESC);
"""

DEFAULT_DB = os.environ.get("PLANNER_DB") or os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "planner-data", "planner.db")


def session_id(token_hash: str) -> str:
    """A stable, non-reversible label for a session, so the account page can name a device."""
    return hashlib.sha256(("session:" + token_hash).encode()).hexdigest()[:16]


def now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def new_id() -> str:
    return uuid.uuid4().hex[:20]


class Store:
    def __init__(self, path: str = DEFAULT_DB):
        self.path = path
        parent = os.path.dirname(path)
        if parent:
            os.makedirs(parent, exist_ok=True)
        with self._conn() as conn:
            conn.executescript(SCHEMA)
            self._migrate(conn)
        with contextlib.suppress(OSError):
            os.chmod(path, 0o600)

    def _migrate(self, conn: sqlite3.Connection) -> None:
        """Bring an older file up to SCHEMA_VERSION, once, without losing a row.

        `CREATE TABLE IF NOT EXISTS` cannot add a column to a table that already exists, so every
        change after v1 is an explicit step here. Steps are idempotent: the column check means the
        same code is safe on a fresh file and on one written before the column existed.
        """
        version = conn.execute("PRAGMA user_version").fetchone()[0]
        if version >= SCHEMA_VERSION:
            return

        def columns(table: str) -> set:
            return {row[1] for row in conn.execute(f"PRAGMA table_info({table})")}

        def ensure(table: str, column: str, ddl: str) -> None:
            if column not in columns(table):
                conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} {ddl}")

        if version < 2:
            # Share links stop working on their own, and a sign-off says who stood behind it.
            ensure("shares", "expires_at", "TEXT")
            ensure("shares", "closed_at", "TEXT")
            ensure("signoffs", "email", "TEXT")
        if version < 3:
            # Account recovery: one table for both the reset and the verification token, and a
            # mark on the user that the address was confirmed.
            ensure("users", "email_verified_at", "TEXT")
            conn.execute(
                "CREATE TABLE IF NOT EXISTS tokens ("
                " token TEXT PRIMARY KEY,"
                " user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,"
                " kind TEXT NOT NULL,"
                " expires_at TEXT NOT NULL,"
                " used_at TEXT,"
                " created_at TEXT NOT NULL)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_tokens_user ON tokens(user_id, kind)")
        if version < 4:
            # Rate limits move out of process memory: two workers behind a proxy must share one
            # budget, and a restart must not hand an attacker a fresh window.
            conn.execute(
                "CREATE TABLE IF NOT EXISTS rate_limits (key TEXT NOT NULL, stamp REAL NOT NULL)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_rate_key ON rate_limits(key, stamp)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_rate_stamp ON rate_limits(stamp)")
        conn.execute(f"PRAGMA user_version = {SCHEMA_VERSION}")

    @contextmanager
    def _conn(self):
        conn = self.connect()
        try:
            yield conn
            conn.commit()
        finally:
            conn.close()

    def connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.path, timeout=10)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA foreign_keys=ON")
        return conn

    # ------------------------------------------------------------------ users
    def create_user(self, email: str, password: str, credits: int = 3) -> Dict[str, Any]:
        with self._conn() as conn:
            cursor = conn.execute(
                "INSERT INTO users (email, password, created_at, credits) VALUES (?, ?, ?, ?)",
                (email, password, now(), credits))
            user_id = cursor.lastrowid
        user = self.user(int(user_id or 0))
        if not user:  # pragma: no cover - the insert just happened on this connection
            raise RuntimeError("the account was written but cannot be read back")
        return user

    def user(self, user_id: int) -> Optional[Dict[str, Any]]:
        with self._conn() as conn:
            row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        return dict(row) if row else None

    def user_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        with self._conn() as conn:
            row = conn.execute("SELECT * FROM users WHERE lower(email) = lower(?)", (email,)).fetchone()
        return dict(row) if row else None

    def set_credits(self, user_id: int, credits: int) -> None:
        with self._conn() as conn:
            conn.execute("UPDATE users SET credits = ? WHERE id = ?", (max(credits, 0), user_id))

    def set_subscription(self, user_id: int, tier: str, status: str, customer: str = "",
                         subscription: str = "", period_end: str = "") -> None:
        with self._conn() as conn:
            conn.execute(
                "UPDATE users SET tier = ?, subscription_status = ?, stripe_customer = COALESCE(NULLIF(?, ''), stripe_customer),"
                " stripe_subscription = COALESCE(NULLIF(?, ''), stripe_subscription),"
                " current_period_end = COALESCE(NULLIF(?, ''), current_period_end) WHERE id = ?",
                (tier, status, customer, subscription, period_end, user_id))

    def user_by_customer(self, customer: str) -> Optional[Dict[str, Any]]:
        with self._conn() as conn:
            row = conn.execute("SELECT * FROM users WHERE stripe_customer = ?", (customer,)).fetchone()
        return dict(row) if row else None

    # ------------------------------------------------------- account recovery
    def create_token(self, user_id: int, kind: str, ttl_seconds: int) -> str:
        """Returns the raw token once; only its SHA-256 is stored, exactly like a session."""
        from planner.product import auth  # local import: auth imports nothing from here
        raw = secrets.token_urlsafe(32)
        expires = (datetime.now(timezone.utc) + timedelta(seconds=int(ttl_seconds))).isoformat(timespec="seconds")
        with self._conn() as conn:
            conn.execute("INSERT INTO tokens (token, user_id, kind, expires_at, created_at)"
                         " VALUES (?, ?, ?, ?, ?)",
                         (auth.hash_token(raw), user_id, kind, expires, now()))
        return raw

    def token_user(self, kind: str, raw: str) -> Optional[Dict[str, Any]]:
        """The user this token belongs to, if it is unused and unexpired. Never tells you which failed."""
        from planner.product import auth
        if not raw:
            return None
        with self._conn() as conn:
            row = conn.execute(
                "SELECT u.* FROM tokens t JOIN users u ON u.id = t.user_id"
                " WHERE t.token = ? AND t.kind = ? AND t.used_at IS NULL AND t.expires_at > ?",
                (auth.hash_token(raw), kind, now())).fetchone()
        return dict(row) if row else None

    def use_token(self, raw: str, kind: str) -> None:
        from planner.product import auth
        with self._conn() as conn:
            conn.execute("UPDATE tokens SET used_at = ? WHERE token = ? AND kind = ? AND used_at IS NULL",
                         (now(), auth.hash_token(raw), kind))

    def set_email_verified(self, user_id: int) -> None:
        with self._conn() as conn:
            conn.execute("UPDATE users SET email_verified_at = COALESCE(email_verified_at, ?) WHERE id = ?",
                         (now(), user_id))

    def set_email(self, user_id: int, email: str) -> None:
        """A new address is unverified until the link is opened, so the old proof does not carry over."""
        with self._conn() as conn:
            conn.execute("UPDATE users SET email = ?, email_verified_at = NULL WHERE id = ?",
                         (email, user_id))

    def set_password(self, user_id: int, password_hash: str) -> None:
        """One place that changes a password, so no caller forgets to end the other sessions."""
        with self._conn() as conn:
            conn.execute("UPDATE users SET password = ? WHERE id = ?", (password_hash, user_id))
            conn.execute("DELETE FROM sessions WHERE user_id = ?", (user_id,))

    def purge_tokens(self) -> None:
        with self._conn() as conn:
            conn.execute("DELETE FROM tokens WHERE expires_at <= ?", (now(),))

    # --------------------------------------------------------------- sessions
    def create_session(self, token: str, user_id: int, expires_at: str, ip: str, agent: str) -> None:
        with self._conn() as conn:
            conn.execute("INSERT INTO sessions (token, user_id, created_at, expires_at, ip, agent)"
                         " VALUES (?, ?, ?, ?, ?, ?)", (token, user_id, now(), expires_at, ip, agent))

    def session_user(self, token: str) -> Optional[Dict[str, Any]]:
        with self._conn() as conn:
            row = conn.execute(
                "SELECT u.* FROM sessions s JOIN users u ON u.id = s.user_id WHERE s.token = ? AND s.expires_at > ?",
                (token, now())).fetchone()
        return dict(row) if row else None

    def delete_session(self, token: str) -> None:
        with self._conn() as conn:
            conn.execute("DELETE FROM sessions WHERE token = ?", (token,))

    def purge_sessions(self) -> None:
        with self._conn() as conn:
            conn.execute("DELETE FROM sessions WHERE expires_at <= ?", (now(),))

    def delete_sessions_for(self, user_id: int) -> None:
        with self._conn() as conn:
            conn.execute("DELETE FROM sessions WHERE user_id = ?", (user_id,))

    def sessions_for(self, user_id: int) -> List[Dict[str, Any]]:
        """The signed-in devices, newest first. The raw token is never returned, only an opaque id
        derived from its hash, so a listing cannot be replayed as a login."""
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT token, created_at, expires_at, ip, agent FROM sessions"
                " WHERE user_id = ? AND expires_at > ? ORDER BY created_at DESC",
                (user_id, now())).fetchall()
        return [{"id": session_id(row["token"]), "created_at": row["created_at"],
                 "expires_at": row["expires_at"], "ip": row["ip"] or "", "agent": row["agent"] or ""}
                for row in rows]

    def revoke_session(self, user_id: int, public_id: str) -> bool:
        """Only a session that belongs to this user can be revoked, matched by its public id."""
        with self._conn() as conn:
            rows = conn.execute("SELECT token FROM sessions WHERE user_id = ?", (user_id,)).fetchall()
            for row in rows:
                if session_id(row["token"]) == public_id:
                    conn.execute("DELETE FROM sessions WHERE token = ?", (row["token"],))
                    return True
        return False

    def revoke_other_sessions(self, user_id: int, keep_token: str) -> int:
        with self._conn() as conn:
            cursor = conn.execute("DELETE FROM sessions WHERE user_id = ? AND token != ?",
                                  (user_id, keep_token))
            return cursor.rowcount

    # ------------------------------------------------------------ rate limits
    def rate_allow(self, key: str, limit: int, window_seconds: int) -> bool:
        """One shared sliding window, in SQLite. A row is a hit; old hits are pruned on the way in."""
        now = time.time()
        cutoff = now - window_seconds
        with self._conn() as conn:
            conn.execute("DELETE FROM rate_limits WHERE stamp < ?", (now - 3600,))
            hits = conn.execute("SELECT COUNT(*) FROM rate_limits WHERE key = ? AND stamp >= ?",
                                (key, cutoff)).fetchone()[0]
            if hits >= limit:
                return False
            conn.execute("INSERT INTO rate_limits (key, stamp) VALUES (?, ?)", (key, now))
            return True

    def rate_reset(self, key: str) -> None:
        with self._conn() as conn:
            conn.execute("DELETE FROM rate_limits WHERE key = ?", (key,))

    # --------------------------------------------------------------- projects
    def create_project(self, user_id: int, idea: str, answers: dict, title: str = "") -> Dict[str, Any]:
        project_id = new_id()
        stamp = now()
        with self._conn() as conn:
            conn.execute("INSERT INTO projects (id, user_id, idea, answers, title, created_at, updated_at)"
                         " VALUES (?, ?, ?, ?, ?, ?, ?)",
                         (project_id, user_id, idea, _json(answers), title or idea[:120], stamp, stamp))
        return self.project(project_id, user_id)  # type: ignore[return-value]

    def project(self, project_id: str, user_id: int) -> Optional[Dict[str, Any]]:
        """A project its owner can open, and one someone was invited to by the email they signed up with."""
        with self._conn() as conn:
            row = conn.execute(
                "SELECT p.*, CASE WHEN p.user_id = ? THEN 'owner' ELSE m.role END AS access"
                " FROM projects p LEFT JOIN members m ON m.project_id = p.id"
                " AND m.email = (SELECT lower(email) FROM users WHERE id = ?)"
                " WHERE p.id = ? AND (p.user_id = ? OR m.id IS NOT NULL)",
                (user_id, user_id, project_id, user_id)).fetchone()
        return dict(row) if row else None

    def projects(self, user_id: int) -> List[Dict[str, Any]]:
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT p.*, CASE WHEN p.user_id = ? THEN 'owner' ELSE m.role END AS access,"
                " (SELECT COUNT(*) FROM versions v WHERE v.project_id = p.id) AS versions"
                " FROM projects p LEFT JOIN members m ON m.project_id = p.id"
                " AND m.email = (SELECT lower(email) FROM users WHERE id = ?)"
                " WHERE p.user_id = ? OR m.id IS NOT NULL ORDER BY p.updated_at DESC",
                (user_id, user_id, user_id)).fetchall()
        return [dict(row) for row in rows]

    def touch_project(self, project_id: str, answers: Optional[dict] = None, title: str = "") -> None:
        with self._conn() as conn:
            if answers is not None:
                conn.execute("UPDATE projects SET answers = ?, updated_at = ?, title = COALESCE(NULLIF(?, ''), title)"
                             " WHERE id = ?", (_json(answers), now(), title, project_id))
            else:
                conn.execute("UPDATE projects SET updated_at = ? WHERE id = ?", (now(), project_id))

    def delete_project(self, project_id: str, user_id: int) -> bool:
        with self._conn() as conn:
            cursor = conn.execute("DELETE FROM projects WHERE id = ? AND user_id = ?", (project_id, user_id))
        return cursor.rowcount > 0

    # --------------------------------------------------------------- versions
    def add_version(self, project_id: str, plan: dict, composed: dict, meta: dict, answers: dict) -> Dict[str, Any]:
        version_id = new_id()
        with self._conn() as conn:
            number = (conn.execute("SELECT COALESCE(MAX(number), 0) + 1 FROM versions WHERE project_id = ?",
                                   (project_id,)).fetchone()[0])
            conn.execute("INSERT INTO versions (id, project_id, number, plan, composed, meta, answers, created_at)"
                         " VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                         (version_id, project_id, number, _json(plan), _json(composed), _json(meta),
                          _json(answers), now()))
        return self.version(version_id)  # type: ignore[return-value]

    def merge_version_meta(self, version_id: str, patch: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Update a version's metadata in place — clarifications are cached there, sections are not."""
        version = self.version(version_id)
        if not version:
            return None
        meta = json.loads(version["meta"] or "{}")
        meta.update(patch)
        with self._conn() as conn:
            conn.execute("UPDATE versions SET meta = ? WHERE id = ?", (_json(meta), version_id))
        return self.version(version_id)

    def version(self, version_id: str, user_id: Optional[int] = None) -> Optional[Dict[str, Any]]:
        with self._conn() as conn:
            if user_id is None:
                row = conn.execute("SELECT * FROM versions WHERE id = ?", (version_id,)).fetchone()
            else:
                row = conn.execute(
                    "SELECT v.* FROM versions v JOIN projects p ON p.id = v.project_id"
                    " LEFT JOIN members m ON m.project_id = p.id"
                    " AND m.email = (SELECT lower(email) FROM users WHERE id = ?)"
                    " WHERE v.id = ? AND (p.user_id = ? OR m.id IS NOT NULL)",
                    (user_id, version_id, user_id)).fetchone()
        return dict(row) if row else None

    def versions(self, project_id: str) -> List[Dict[str, Any]]:
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT id, number, meta, created_at FROM versions WHERE project_id = ? ORDER BY number DESC",
                (project_id,)).fetchall()
        return [dict(row) for row in rows]

    # ------------------------------------------------------------------- jobs
    def create_job(self, user_id: int, project_id: str) -> Dict[str, Any]:
        job_id = new_id()
        stamp = now()
        with self._conn() as conn:
            conn.execute("INSERT INTO jobs (id, user_id, project_id, status, stage, created_at, updated_at)"
                         " VALUES (?, ?, ?, 'queued', 'queued', ?, ?)", (job_id, user_id, project_id, stamp, stamp))
        return self.job(job_id)  # type: ignore[return-value]

    def job(self, job_id: str) -> Optional[Dict[str, Any]]:
        with self._conn() as conn:
            row = conn.execute("SELECT * FROM jobs WHERE id = ?", (job_id,)).fetchone()
        return dict(row) if row else None

    def update_job(self, job_id: str, **fields: Any) -> None:
        if not fields:
            return
        allowed = {"status", "stage", "detail", "error", "version_id"}
        sets = ", ".join(f"{key} = ?" for key in fields if key in allowed)
        values = [value for key, value in fields.items() if key in allowed]
        if not sets:
            return
        with self._conn() as conn:
            conn.execute(f"UPDATE jobs SET {sets}, updated_at = ? WHERE id = ?", (*values, now(), job_id))

    # ---------------------------------------------------------------- members
    def add_member(self, project_id: str, email: str, role: str, invited_by: int) -> Dict[str, Any]:
        member_id = new_id()
        with self._conn() as conn:
            conn.execute("INSERT OR REPLACE INTO members (id, project_id, email, role, invited_by, created_at)"
                         " VALUES (?, ?, ?, ?, ?, ?)",
                         (member_id, project_id, email.strip().lower()[:200], role, invited_by, now()))
            row = conn.execute("SELECT * FROM members WHERE project_id = ? AND email = ?",
                               (project_id, email.strip().lower()[:200])).fetchone()
        return dict(row)

    def members(self, project_id: str) -> List[Dict[str, Any]]:
        with self._conn() as conn:
            rows = conn.execute("SELECT * FROM members WHERE project_id = ? ORDER BY created_at",
                                (project_id,)).fetchall()
        return [dict(row) for row in rows]

    def remove_member(self, member_id: str, project_id: str) -> bool:
        with self._conn() as conn:
            cursor = conn.execute("DELETE FROM members WHERE id = ? AND project_id = ?",
                                  (member_id, project_id))
        return cursor.rowcount > 0

    # --------------------------------------------------------------- comments
    def add_comment(self, version_id: str, project_id: str, user_id: int, author: str,
                    body: str, area: str = "") -> Dict[str, Any]:
        comment_id = new_id()
        with self._conn() as conn:
            conn.execute(
                "INSERT INTO comments (id, version_id, project_id, user_id, author, body, area, created_at)"
                " VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                (comment_id, version_id, project_id, user_id, author[:120], body[:4000], area[:8], now()))
            row = conn.execute("SELECT * FROM comments WHERE id = ?", (comment_id,)).fetchone()
        return dict(row)

    def comments(self, version_id: str, limit: int = 200) -> List[Dict[str, Any]]:
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT id, user_id, author, body, area, created_at FROM comments"
                " WHERE version_id = ? ORDER BY created_at LIMIT ?", (version_id, limit)).fetchall()
        return [dict(row) for row in rows]

    def delete_comment(self, comment_id: str, user_id: int) -> bool:
        with self._conn() as conn:
            cursor = conn.execute("DELETE FROM comments WHERE id = ? AND user_id = ?",
                                  (comment_id, user_id))
        return cursor.rowcount > 0

    # ----------------------------------------------------------------- shares
    def create_share(self, version_id: str, user_id: int, label: str = "", signoff: bool = False,
                     days: int = 30) -> Dict:
        token = secrets.token_urlsafe(18)
        expires = None
        if days > 0:
            expires = (datetime.now(timezone.utc) + timedelta(days=days)).strftime("%Y-%m-%dT%H:%M:%SZ")
        with self._conn() as conn:
            conn.execute(
                "INSERT INTO shares (token, version_id, user_id, label, signoff, created_at, expires_at)"
                " VALUES (?, ?, ?, ?, ?, ?, ?)",
                (token, version_id, user_id, label[:80], 1 if signoff else 0, now(), expires))
            row = conn.execute("SELECT * FROM shares WHERE token = ?", (token,)).fetchone()
        return dict(row)

    def share(self, token: str) -> Optional[Dict[str, Any]]:
        with self._conn() as conn:
            row = conn.execute(
                "SELECT s.*, v.plan, v.composed, v.meta, v.number, p.idea, p.title, p.id AS project_id"
                " FROM shares s JOIN versions v ON v.id = s.version_id"
                " JOIN projects p ON p.id = v.project_id WHERE s.token = ?", (token,)).fetchone()
        return dict(row) if row else None

    def shares_for(self, version_id: str, user_id: int) -> List[Dict[str, Any]]:
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT * FROM shares WHERE version_id = ? AND user_id = ? ORDER BY created_at DESC",
                (version_id, user_id)).fetchall()
            result = []
            for row in rows:
                share = dict(row)
                share["signoffs"] = [dict(item) for item in conn.execute(
                    "SELECT name, role, decision, note, created_at, email FROM signoffs"
                    " WHERE token = ? ORDER BY created_at", (row["token"],)).fetchall()]
                share["state"] = self.share_state(share)
                result.append(share)
        return result

    def signoffs_for(self, token: str) -> List[Dict[str, Any]]:
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT name, role, decision, note, created_at, email FROM signoffs"
                " WHERE token = ? ORDER BY created_at", (token,)).fetchall()
        return [dict(row) for row in rows]

    def revoke_share(self, token: str, user_id: int) -> bool:
        with self._conn() as conn:
            cursor = conn.execute("UPDATE shares SET revoked = 1 WHERE token = ? AND user_id = ?",
                                  (token, user_id))
        return cursor.rowcount > 0

    def close_share(self, token: str, user_id: int) -> bool:
        """Close a link now, without deleting what was signed against it."""
        with self._conn() as conn:
            cursor = conn.execute(
                "UPDATE shares SET closed_at = ? WHERE token = ? AND user_id = ? AND closed_at IS NULL",
                (now(), token, user_id))
        return cursor.rowcount > 0

    def share_state(self, share: Dict[str, Any]) -> str:
        """open | closed | expired | revoked — the order matters: a revoked link is gone."""
        if share.get("revoked"):
            return "revoked"
        if share.get("closed_at"):
            return "closed"
        expires = share.get("expires_at")
        if expires and expires <= datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"):
            return "expired"
        return "open"

    def touch_share(self, token: str) -> None:
        with self._conn() as conn:
            conn.execute("UPDATE shares SET opens = opens + 1, last_opened_at = ? WHERE token = ?",
                         (now(), token))

    def add_signoff(self, token: str, version_id: str, name: str, role: str, decision: str,
                    note: str, ip: str, email: str = "") -> Dict[str, Any]:
        signoff_id = new_id()
        with self._conn() as conn:
            conn.execute(
                "INSERT INTO signoffs (id, token, version_id, name, role, decision, note, created_at, ip, email)"
                " VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (signoff_id, token, version_id, name[:80], role[:80], decision[:20], note[:2000], now(),
                 ip, email[:120]))
            row = conn.execute("SELECT * FROM signoffs WHERE id = ?", (signoff_id,)).fetchone()
        return dict(row)

    # ------------------------------------------------------------------ account
    def delete_user(self, user_id: int) -> None:
        """Delete the account and everything that pointed at it.

        Not a soft flag: the rows go. `shares` and `signoffs` carry no foreign key to a user, so they
        are removed explicitly; sessions cascade, and projects cascade to versions, jobs, comments and
        members.
        """
        with self._conn() as conn:
            conn.execute("DELETE FROM signoffs WHERE token IN (SELECT token FROM shares WHERE user_id = ?)",
                         (user_id,))
            conn.execute("DELETE FROM shares WHERE user_id = ?", (user_id,))
            conn.execute("DELETE FROM usage_days WHERE user_id = ?", (user_id,))
            conn.execute("DELETE FROM events WHERE user_id = ?", (user_id,))
            conn.execute("DELETE FROM users WHERE id = ?", (user_id,))
            conn.execute("PRAGMA foreign_keys=ON")

    def export_user(self, user_id: int) -> Dict[str, Any]:
        """Everything this account put into the product, in one object. No password, no hashes."""
        with self._conn() as conn:
            user = conn.execute(
                "SELECT id, email, created_at, tier, credits, subscription_status, current_period_end"
                " FROM users WHERE id = ?", (user_id,)).fetchone()
            if not user:
                return {}
            projects = [dict(row) for row in conn.execute(
                "SELECT id, idea, answers, title, created_at, updated_at FROM projects WHERE user_id = ?",
                (user_id,)).fetchall()]
            versions = [dict(row) for row in conn.execute(
                "SELECT v.id, v.project_id, v.number, v.plan, v.composed, v.meta, v.created_at"
                " FROM versions v JOIN projects p ON p.id = v.project_id WHERE p.user_id = ?",
                (user_id,)).fetchall()]
            comments = [dict(row) for row in conn.execute(
                "SELECT c.id, c.version_id, c.author, c.body, c.created_at FROM comments c"
                " JOIN projects p ON p.id = c.project_id WHERE p.user_id = ?", (user_id,)).fetchall()]
            members = [dict(row) for row in conn.execute(
                "SELECT m.id, m.project_id, m.email, m.role, m.created_at FROM members m"
                " JOIN projects p ON p.id = m.project_id WHERE p.user_id = ?", (user_id,)).fetchall()]
            shares = [dict(row) for row in conn.execute(
                "SELECT token, version_id, label, signoff, revoked, opens, created_at, last_opened_at,"
                " expires_at, closed_at FROM shares WHERE user_id = ?", (user_id,)).fetchall()]
            signoffs = [dict(row) for row in conn.execute(
                "SELECT s.name, s.role, s.decision, s.note, s.created_at, s.email FROM signoffs s"
                " JOIN shares sh ON sh.token = s.token WHERE sh.user_id = ?", (user_id,)).fetchall()]
            events = [dict(row) for row in conn.execute(
                "SELECT kind, detail, created_at FROM events WHERE user_id = ?", (user_id,)).fetchall()]
            usage = [dict(row) for row in conn.execute(
                "SELECT day, kind, count FROM usage_days WHERE user_id = ?", (user_id,)).fetchall()]
        for row in versions:
            for key in ("plan", "composed", "meta"):
                with contextlib.suppress(json.JSONDecodeError):
                    row[key] = json.loads(row[key] or "{}")
        for row in projects:
            with contextlib.suppress(json.JSONDecodeError):
                row["answers"] = json.loads(row["answers"] or "{}")
        return {"user": dict(user), "projects": projects, "versions": versions,
                "comments": comments, "members": members, "shares": shares,
                "signoffs": signoffs, "events": events, "usage": usage}

    # -------------------------------------------------------------------- usage
    def bump_usage(self, user_id: int, kind: str) -> None:
        """A counter per person per day. Not a metric to sell; the number the account can see."""
        day = datetime.now(timezone.utc).strftime("%Y-%m-%d")
        with self._conn() as conn:
            conn.execute(
                "INSERT INTO usage_days (user_id, day, kind, count) VALUES (?, ?, ?, 1)"
                " ON CONFLICT(user_id, day, kind) DO UPDATE SET count = count + 1",
                (user_id, day, kind[:40]))

    def usage_days(self, user_id: int, limit: int = 30) -> List[Dict[str, Any]]:
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT day, kind, count FROM usage_days WHERE user_id = ?"
                " ORDER BY day DESC, kind LIMIT ?", (user_id, limit)).fetchall()
        return [dict(row) for row in rows]

    # ----------------------------------------------------------------- events
    def event(self, user_id: Optional[int], kind: str, detail: str = "") -> None:
        with self._conn() as conn:
            conn.execute("INSERT INTO events (user_id, kind, detail, created_at) VALUES (?, ?, ?, ?)",
                         (user_id, kind, detail[:500], now()))

    def events_for(self, user_id: int, limit: int = 50) -> List[Dict[str, Any]]:
        with self._conn() as conn:
            rows = conn.execute("SELECT * FROM events WHERE user_id = ? ORDER BY id DESC LIMIT ?",
                                (user_id, limit)).fetchall()
        return [dict(row) for row in rows]

    def usage_since(self, user_id: int, since: str) -> int:
        with self._conn() as conn:
            row = conn.execute("SELECT COUNT(*) FROM events WHERE user_id = ? AND kind = 'generate'"
                               " AND created_at >= ?", (user_id, since)).fetchone()
        return int(row[0])

    # --------------------------------------------------------------- webhooks
    def webhook_seen(self, event_id: str, kind: str, payload: str) -> bool:
        """Record and answer: True when this event had already been handled."""
        with self._conn() as conn:
            exists = conn.execute("SELECT 1 FROM webhooks WHERE id = ?", (event_id,)).fetchone()
            if exists:
                return True
            conn.execute("INSERT INTO webhooks (id, kind, payload, received_at) VALUES (?, ?, ?, ?)",
                         (event_id, kind, payload[:20000], now()))
        return False


def _json(value: Any) -> str:
    import json
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))
