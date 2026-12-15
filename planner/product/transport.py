"""The HTTP layer: one request in, one response out, and nothing about the plan.

Split from `server.py` so that the routes read as routes. This module knows about sockets, headers,
cross-origin checks, cookies, static files and how to turn an exception into a status code; it knows
nothing about plans, accounts or money.
"""
from __future__ import annotations

import json
import mimetypes
import os
import re
import traceback
import urllib.parse
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler
from typing import Any, Dict, Optional, Tuple

from planner import VERSION
from planner.ai import ModelError
from planner.product import auth, billing
from planner import security

HERE = os.path.dirname(os.path.abspath(__file__))
WEB = os.path.join(HERE, "web")


def _build_stamp() -> str:
    """Which bundle this process is serving. A cached page cannot lie about its own age."""
    try:
        newest = max(os.path.getmtime(os.path.join(WEB, name))
                     for name in ("app.js", "styles.css", "index.html", "sw.js"))
    except OSError:  # pragma: no cover - a missing file is a broken checkout
        return ""
    return datetime.fromtimestamp(newest, timezone.utc).isoformat(timespec="seconds")


BUILD = _build_stamp()
PLAYGROUND = os.path.join(os.path.dirname(HERE), "web")
MAX_BODY = 1024 * 1024
STATIC = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/app.js": ("app.js", "text/javascript; charset=utf-8"),
    "/styles.css": ("styles.css", "text/css; charset=utf-8"),
    "/manifest.webmanifest": ("manifest.webmanifest", "application/manifest+json"),
    "/icon.svg": ("icon.svg", "image/svg+xml"),
    "/sw.js": ("sw.js", "text/javascript; charset=utf-8"),
    # A link someone can paste: the page is the same shell, the hash picks the view.
    "/skills": ("index.html", "text/html; charset=utf-8"),
    "/account": ("index.html", "text/html; charset=utf-8"),
}
PLAY_FILES = {"/play": "index.html", "/play/": "index.html", "/play/app.js": "app.js",
              "/play/styles.css": "styles.css", "/play/favicon.svg": "favicon.svg"}


class HttpError(Exception):
    def __init__(self, status: int, message: str):
        super().__init__(message)
        self.status = status
        self.message = message




class Handler(BaseHTTPRequestHandler):
    server_version = "app-planner-product/" + VERSION
    app: Any = None  # set by serve(): an App, typed loosely to avoid a cycle

    def log_message(self, fmt: str, *args) -> None:
        if os.environ.get("PLANNER_QUIET") != "1":
            print(f"{self.address_string()} {fmt % args}")

    # -- responses
    def _send(self, status: int, body: bytes, content_type: str, extra: Optional[Dict[str, str]] = None) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        https = (self.headers.get("X-Forwarded-Proto") or "").lower() == "https"
        for key, value in security.headers(https).items():
            self.send_header(key, value)
        headers = {"Cache-Control": "no-store", **(extra or {})}
        for key, value in headers.items():
            self.send_header(key, value)
        self.end_headers()
        if self.command != "HEAD":  # a HEAD response carries the headers, never the body
            self.wfile.write(body)

    def _json(self, status: int, payload: Any, extra: Optional[Dict[str, str]] = None) -> None:
        self._send(status, json.dumps(payload, ensure_ascii=False).encode(), "application/json; charset=utf-8", extra)

    def _static(self, filename: str, content_type: str) -> None:
        path = os.path.join(WEB, filename)
        if not os.path.isfile(path):
            return self._json(404, {"error": "not found"})
        with open(path, "rb") as handle:
            # The page and the worker change with the code; a browser that caches them serves a
            # version of the app that no longer exists. Everything else may be cached briefly.
            self._send(200, handle.read(), content_type, extra={"Cache-Control": "no-cache"})

    def _redirect(self, location: str) -> None:
        self.send_response(303)
        self.send_header("Location", location)
        self.send_header("Content-Length", "0")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()

    def _form(self) -> dict:
        """A plain HTML form posts urlencoded, not JSON; the sign-off page is the only such caller."""
        length = int(self.headers.get("Content-Length") or 0)
        if length > 64 * 1024:
            raise HttpError(413, "request too large")
        raw = self.rfile.read(length) if length else b""
        parsed = urllib.parse.parse_qs(raw.decode("utf-8", "replace"))
        return {key: values[-1][:4000] for key, values in parsed.items()}

    # -- request helpers
    def _context(self) -> dict:
        cookies = auth.parse_cookies(self.headers.get("Cookie", ""))
        token = cookies.get(auth.COOKIE, "")
        user = self.app.store.session_user(auth.hash_token(token)) if token else None
        proto = (self.headers.get("X-Forwarded-Proto") or "http").lower()
        host = self.headers.get("Host") or "localhost"
        return {"user": user, "token": token, "ip": self.client_address[0],
                "agent": self.headers.get("User-Agent", "")[:200],
                "https": proto == "https", "base_url": f"{proto}://{host}",
                "android": "android" in (self.headers.get("X-Client") or "").lower(),
                "origin": self.headers.get("Origin", ""), "host": host,
                "fetch_site": (self.headers.get("Sec-Fetch-Site") or "").lower(),
                "forwarded_host": self.headers.get("X-Forwarded-Host", ""),
                "stripe_signature": self.headers.get("Stripe-Signature", "")}

    def _body(self) -> Tuple[dict, bytes]:
        length = int(self.headers.get("Content-Length") or 0)
        if length > MAX_BODY:
            raise HttpError(413, "request too large")
        raw = self.rfile.read(length) if length else b""
        if not raw:
            return {}, b""
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            raise HttpError(400, "invalid JSON") from None
        return (data if isinstance(data, dict) else {}), raw

    def _same_origin(self, ctx: dict) -> bool:
        """Session cookies are SameSite=Lax, so a cross-site form post has no cookie to abuse.
        This is the second lock: a browser that names another site as the origin is refused,
        even when a reverse proxy rewrote Host (we then trust X-Forwarded-Host)."""
        if ctx.get("fetch_site") == "cross-site":
            return False
        origin = ctx.get("origin") or ""
        if not origin:
            return True  # same-origin fetch always sends Origin; absence means a scripted client
        netloc = urllib.parse.urlparse(origin).netloc
        allowed = {ctx["host"], ctx.get("forwarded_host") or ""}
        allowed.update(part.strip() for part in os.environ.get("PLANNER_ALLOWED_ORIGINS", "").split(","))
        return netloc in {value for value in allowed if value}

    def _public_origin(self, ctx: dict) -> str:
        """Where this deployment is reachable from, for absolute URLs in robots and the sitemap."""
        configured = (os.environ.get("PLANNER_PUBLIC_URL") or "").strip()
        return (configured or ctx.get("base_url") or "").rstrip("/")

    def _discoverability(self, path: str, ctx: dict) -> None:
        """`robots.txt` and `sitemap.xml` for the product surface. The app itself is a hash SPA, so
        `/` is the only URL a crawler can index without JavaScript; that is what the sitemap says."""
        origin = self._public_origin(ctx)
        if path == "/robots.txt":
            lines = ["User-agent: *", "Allow: /", "Disallow: /api/", "Disallow: /s/", ""]
            if origin:
                lines += [f"Sitemap: {origin}/sitemap.xml", ""]
            return self._send(200, "\n".join(lines).encode(), "text/plain; charset=utf-8")
        entries = f"  <url><loc>{origin}/</loc></url>" if origin else "  <url><loc>/</loc></url>"
        body = ('<?xml version="1.0" encoding="UTF-8"?>\n'
                '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
                + entries + "\n</urlset>\n")
        self._send(200, body.encode(), "application/xml; charset=utf-8")

    def _dispatch(self, method: str) -> None:
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        query = {key: values[-1] for key, values in urllib.parse.parse_qs(parsed.query).items()}

        if method == "GET" and path in ("/robots.txt", "/sitemap.xml"):
            return self._discoverability(path, self._context())

        if method == "GET" and path in STATIC:
            filename, content_type = STATIC[path]
            return self._static(filename, content_type)
        if method == "GET" and path in PLAY_FILES:
            return self._playground(PLAY_FILES[path])

        # Account recovery: the links in mail are ordinary URLs a browser follows, and the reset
        # form posts like a form, because the page must work without JavaScript.
        if method == "GET" and path == "/api/auth/verify":
            ok = self.app.verify_email_link(query.get("token", ""))
            return self._redirect("/?verified=1" if ok else "/?verified=0")
        if method == "GET" and path == "/api/auth/reset":
            status, page = self.app.reset_page(query.get("token", ""), query.get("error", ""))
            return self._send(status, page.encode(), "text/html; charset=utf-8")
        if method == "POST" and path == "/api/auth/reset" and \
                (self.headers.get("Content-Type") or "").startswith("application/x-www-form-urlencoded"):
            ctx = self._context()
            if not self._same_origin(ctx):
                return self._redirect("/?reset=cross-origin")
            form = self._form()
            try:
                self.app.reset_password({"token": form.get("token", ""), "password": form.get("password", "")}, ctx)
            except HttpError as error:
                return self._redirect("/api/auth/reset?token=" + urllib.parse.quote(form.get("token", ""))
                                      + "&error=" + urllib.parse.quote(error.message))
            return self._send(200, self.app.reset_done_page().encode(), "text/html; charset=utf-8")

        # A shared plan is an HTML page, not a JSON API: it has to open in a mail client's browser.
        share_match = re.fullmatch(r"/s/([A-Za-z0-9_-]{16,64})/?", path)
        if share_match and method == "GET":
            status, html = self.app.share_page_html(share_match.group(1),
                                                    signed=query.get("signed") in ("1", "true"),
                                                    error=query.get("error", ""))
            return self._send(status, html.encode(), "text/html; charset=utf-8",
                              {"X-Robots-Tag": "noindex, nofollow"})
        sign_match = re.fullmatch(r"/s/([A-Za-z0-9_-]{16,64})/sign", path)
        if sign_match and method == "POST":
            token = sign_match.group(1)
            ctx = self._context()
            if not self._same_origin(ctx):
                return self._redirect(f"/s/{token}?error=" + urllib.parse.quote("that form came from another site"))
            form = self._form()
            try:
                self.app.sign_off(token, form, ctx)
            except HttpError as error:
                return self._redirect(f"/s/{token}?error=" + urllib.parse.quote(error.message))
            return self._redirect(f"/s/{token}?signed=1")

        ctx = self._context()
        extra: Dict[str, str] = {}
        try:
            if method in ("POST", "DELETE", "PUT") and not self._same_origin(ctx):
                raise HttpError(403, "cross-origin request refused")
            body, raw = self._body() if method in ("POST", "PUT", "DELETE") else ({}, b"")
            ctx["raw_body"] = raw
            status, payload = self.app.route(method, path, query, body, ctx)
            if ctx.get("set_cookie"):
                extra["Set-Cookie"] = ctx["set_cookie"]
            if ctx.get("clear_cookie"):
                extra["Set-Cookie"] = auth.clear_cookie()
            extra.update(ctx.get("headers") or {})
            self._json(status, payload, extra)
        except HttpError as error:
            self._json(error.status, {"error": error.message})
        except billing.BillingError as error:
            self._json(400, {"error": str(error)})
        except ModelError as error:
            key = str(getattr(self.app.model, "key", "") or "")
            message = f"the model could not answer: {error}"
            self._json(502, {"error": message.replace(key, "[redacted]") if key else message})
        except Exception:  # noqa: BLE001
            traceback.print_exc()
            self._json(500, {"error": "something broke on the server; the log has the detail"})

    def _playground(self, filename: str) -> None:
        path = os.path.join(PLAYGROUND, filename)
        if not os.path.isfile(path):
            return self._json(404, {"error": "not found"})
        with open(path, "rb") as handle:
            body = handle.read()
        content_type = mimetypes.guess_type(filename)[0] or "application/octet-stream"
        if filename.endswith(".js"):
            content_type = "text/javascript; charset=utf-8"
        elif filename.endswith(".css"):
            content_type = "text/css; charset=utf-8"
        elif filename.endswith(".html"):
            content_type = "text/html; charset=utf-8"
        self._send(200, body, content_type)

    def do_GET(self) -> None:  # noqa: N802
        self._dispatch("GET")

    def do_HEAD(self) -> None:  # noqa: N802
        self._dispatch("GET")

    def do_POST(self) -> None:  # noqa: N802
        self._dispatch("POST")

    def do_PUT(self) -> None:  # noqa: N802
        self._dispatch("PUT")

    def do_PATCH(self) -> None:  # noqa: N802
        self._dispatch("PATCH")

    def do_DELETE(self) -> None:  # noqa: N802
        self._dispatch("DELETE")

