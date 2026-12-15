"""Passwords, sessions and rate limits — the parts that are easy to get subtly wrong, kept small."""
from __future__ import annotations

import hashlib
import hmac
import re
import secrets
import threading
import time
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Tuple

ITERATIONS = 210_000
SESSION_TTL = timedelta(days=30)
COOKIE = "planner_session"
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[a-z]{2,}$", re.IGNORECASE)

COMMON_PASSWORDS = {"password", "password1", "12345678910", "qwertyuiop", "letmein123",
                    "planner123", "administrator", "iloveyou1"}


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt, ITERATIONS)
    return f"pbkdf2_sha256${ITERATIONS}${salt.hex()}${digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    try:
        scheme, iterations, salt_hex, digest_hex = stored.split("$")
    except (AttributeError, ValueError):
        return False
    if scheme != "pbkdf2_sha256":
        return False
    expected = bytes.fromhex(digest_hex)
    actual = hashlib.pbkdf2_hmac("sha256", password.encode(), bytes.fromhex(salt_hex), int(iterations))
    return hmac.compare_digest(expected, actual)


def validate_email(email: str) -> str:
    email = (email or "").strip().lower()
    if len(email) > 254 or not EMAIL_RE.match(email):
        raise ValueError("that does not look like an email address")
    return email


def validate_password(password: str) -> str:
    if len(password or "") < 10:
        raise ValueError("use at least 10 characters")
    if len(password) > 200:
        raise ValueError("that password is too long")
    if password.lower() in COMMON_PASSWORDS:
        raise ValueError("that password is one of the first ones anyone tries")
    return password


def new_session() -> Tuple[str, str]:
    """Returns (raw token for the cookie, hash for the database). The raw token is never stored."""
    token = secrets.token_urlsafe(32)
    return token, hash_token(token)


def hash_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def expiry() -> str:
    return (datetime.now(timezone.utc) + SESSION_TTL).isoformat(timespec="seconds")


def cookie_header(token: str, secure: bool) -> str:
    parts = [f"{COOKIE}={token}", "Path=/", "HttpOnly", "SameSite=Lax", f"Max-Age={int(SESSION_TTL.total_seconds())}"]
    if secure:
        parts.append("Secure")
    return "; ".join(parts)


def clear_cookie() -> str:
    return f"{COOKIE}=; Path=/; HttpOnly; SameSite=Lax; Max-Age=0"


def parse_cookies(header: str) -> Dict[str, str]:
    out: Dict[str, str] = {}
    for chunk in (header or "").split(";"):
        if "=" in chunk:
            key, value = chunk.split("=", 1)
            out[key.strip()] = value.strip()
    return out


class RateLimiter:
    """A sliding window shared through the store when one is given, in memory otherwise.

    In memory is right for tests and for a single process. In production the window lives in SQLite,
    so a second worker shares the budget and a restart does not reset it.
    """

    def __init__(self, store: Any = None) -> None:
        self.store = store
        self._hits: Dict[str, List[float]] = {}
        self._lock = threading.Lock()

    def allow(self, key: str, limit: int, window_seconds: int) -> bool:
        if self.store is not None:
            return bool(self.store.rate_allow(key, limit, window_seconds))
        now = time.time()
        with self._lock:
            hits = [stamp for stamp in self._hits.get(key, []) if now - stamp < window_seconds]
            if len(hits) >= limit:
                self._hits[key] = hits
                return False
            hits.append(now)
            self._hits[key] = hits
            if len(self._hits) > 20_000:  # keep the map from growing without bound
                self._hits = {k: v for k, v in self._hits.items() if v and now - v[-1] < window_seconds}
            return True

    def reset(self, key: str) -> None:
        if self.store is not None:
            return self.store.rate_reset(key)
        with self._lock:
            self._hits.pop(key, None)


def entitlements(user: dict) -> dict:
    """What this account may do right now. Server-side only; the client is never trusted."""
    tier = user.get("tier") or "free"
    credits = int(user.get("credits") or 0)
    return {
        "tier": tier,
        "credits": credits,
        "ai_generations": "unlimited" if tier == "pro" else credits,
        "can_compose_with_model": tier == "pro" or credits > 0,
        "framework_drafts": "unlimited",
    }


def spend_credit(store, user: dict) -> None:
    if (user.get("tier") or "free") != "pro" and int(user.get("credits") or 0) > 0:
        store.set_credits(user["id"], int(user["credits"]) - 1)


def mask_email(email: str) -> str:
    name, _, domain = (email or "").partition("@")
    return f"{name[:2]}***@{domain}" if domain else "***"
