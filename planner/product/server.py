"""The planner product: accounts, projects, AI-composed plans, gate reviews and web-only payments.

Standard library only, like the rest of this repository. One process serves the app, the API and the
open playground at /play. Generation runs in a worker thread and reports progress through a job the
page polls, so a slow model call never blocks the server and a reload does not lose the work.

Payments are deliberately web-only: the Android shell and any native client are refused with 403, and
the UI hides the upgrade path when it is running installed as an app.
"""
from __future__ import annotations

import html
import json
import os
import re
import threading
import traceback
from datetime import datetime, timezone
from http.server import ThreadingHTTPServer
from typing import Any, Optional, Tuple

from planner import VERSION
from planner.ai import Model, ModelError, load
from planner import issues as issue_export
from planner import stack as stack_export
from planner.compose import SECTIONS, clarify, compose, compose_section, render_document
from planner.product import mail, share as share_page
from planner.compliance import pack as compliance_pack
from planner.digest import digest as build_digest
from planner.digest import render_markdown as render_digest
from planner.skills import (BACKGROUNDS, GOALS, catalogue as skill_catalogue,
                            verified_on as skills_verified_on)
from planner.variants import compare as compare_variants, render_markdown as render_variants
from planner.diff import diff, render_diff
from planner.engine import Planner
from planner.product import auth, billing
from planner.product.db import Store, session_id
from planner.review import register_template, render_review, review
from planner.product.transport import BUILD, Handler, HttpError

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
with open(os.path.join(ROOT, "identity.json"), encoding="utf-8") as _identity:
    IDENTITY = json.load(_identity)

MAX_PROJECTS = 50
MAX_VERSIONS = 40

class App:
    def __init__(self, store: Store, model: Optional[Model] = None):
        self.store = store
        self.model = model if model is not None else load()
        self.planner = Planner()
        self.limiter = auth.RateLimiter(store)

    # ------------------------------------------------------------------ helpers
    def entitlements(self, user: dict) -> dict:
        return auth.entitlements(user)

    def public_user(self, user: dict) -> dict:
        return {"id": user["id"], "email": user["email"], "tier": user["tier"],
                "created_at": user["created_at"],
                "email_verified": bool(user.get("email_verified_at")),
                "entitlements": self.entitlements(user),
                "subscription": {"status": user.get("subscription_status") or "",
                                 "current_period_end": user.get("current_period_end") or ""}}

    def model_config(self) -> dict:
        """What a client may know. Not the endpoint URL, not the key, never either."""
        described = self.model.describe()
        auto = bool(described.get("auto"))
        names = described.get("models") or ([] if auto else
                                            ([described["model"]] if described.get("model") else []))
        return {"available": described["available"], "provider": described["provider"],
                "model": described["model"], "models": names, "auto": auto,
                "sectioned": bool(described.get("sectioned")),
                "multi": len(names) > 1 or bool(described.get("auto"))}

    def shell(self) -> dict:
        """The one shell, from `identity.json`, with the catalogue resolved for this deployment.

        The planner is a separate service; when `PLANNER_CATALOGUE_URL` is set the header and footer
        link back to the catalogue, so the two deployments read as one product. When it is not set,
        the same columns link to the source instead of inventing a URL.
        """
        catalogue = (os.environ.get("PLANNER_CATALOGUE_URL") or "").strip().rstrip("/")
        repository = IDENTITY["repository"]

        def resolve(link: dict) -> dict:
            href = link["href"]
            if catalogue and href.startswith("/"):
                href = catalogue + href
            return {"label": link["label"], "href": href}

        explore = ([resolve(link) for link in IDENTITY["footer"]["explore"]] if catalogue
                   else [{"label": "Catalogue source", "href": repository}])
        trust = ([resolve(link) for link in IDENTITY["footer"]["trust"]] if catalogue
                 else [{"label": "Security policy", "href": IDENTITY["security"]}])
        return {
            "name": IDENTITY["name"], "planner": IDENTITY["planner"],
            "tagline": IDENTITY["tagline"], "repository": repository,
            "catalogue_url": catalogue,
            "nav": [{"label": item["label"], "href": item["href"]} for item in IDENTITY["plannerNav"]],
            "footer": [
                {"heading": "Planner", "links": [{"label": item["label"], "href": item["href"]}
                                                 for item in IDENTITY["plannerNav"]]},
                {"heading": "Catalogue", "links": explore},
                {"heading": "Trust", "links": trust},
                {"heading": "Project", "links": [{"label": item["label"], "href": item["href"]}
                                                 for item in IDENTITY["footer"]["project"]]},
            ],
        }

    def config(self) -> dict:
        return {"version": VERSION, "build": BUILD, "model": self.model_config(),
                "billing": billing.config(),
                "plans": billing.public_plans(), "sections": SECTIONS,
                "limits": {"projects": MAX_PROJECTS, "versions": MAX_VERSIONS},
                "shell": self.shell()}

    # ------------------------------------------------------------------- routes
    def route(self, method: str, path: str, query: dict, body: dict, ctx: dict) -> Tuple[int, Any]:
        user = ctx.get("user")

        if method == "GET" and path == "/api/health":
            return 200, {"ok": True, "version": VERSION, "build": BUILD}
        if method == "GET" and path == "/api/config":
            return 200, self.config()

        if method == "GET" and path == "/api/skills":
            rows = skill_catalogue()
            return 200, {"skills": [{key: row[key] for key in
                                     ("id", "name", "category", "tier", "hours", "verified_on")}
                                    | {"repositories": len(row["repositories"]), "short": row["short"]}
                                    for row in rows],
                         "repositories": sum(len(row["repositories"]) for row in rows),
                         "verified_on": skills_verified_on(),
                         "backgrounds": BACKGROUNDS, "goals": GOALS}
        if method == "POST" and path == "/api/skills/plan":
            if not self.limiter.allow(f"skills:{ctx.get('ip', '')}", 30, 600):
                raise HttpError(429, "slow down a little")
            from planner.skills import plan_for
            try:
                path_payload = plan_for(str(body.get("background") or ""), str(body.get("goal") or ""),
                                        body.get("hours") if body.get("hours") not in (None, "") else 6,
                                        language=body.get("language") or None,
                                        known=[str(item) for item in (body.get("known") or [])])
            except ValueError as error:
                raise HttpError(400, str(error)) from None
            return 200, {"path": path_payload}

        if method == "GET" and path == "/api/templates":
            from planner.templates import list_templates
            return 200, {"templates": list_templates()}

        # The open playground at /play uses these two; no account, rate-limited per address.
        if method == "GET" and path == "/api/questions":
            return 200, {"questions": self.planner.questions}
        if method == "POST" and path == "/api/plan":
            if not self.limiter.allow(f"play:{ctx.get('ip','')}", 30, 600):
                raise HttpError(429, "slow down a little")
            from planner.web.server import _plan_payload
            idea = str(body.get("idea") or "").strip()
            if len(idea.split()) < 3:
                raise HttpError(400, "describe the app in a sentence")
            try:
                return 200, _plan_payload(idea, self.clean_answers(body.get("answers") or {}))
            except ValueError as error:
                raise HttpError(400, str(error)) from None

        # ---- auth
        if method == "POST" and path == "/api/auth/register":
            return 200, self.register(body, ctx)
        if method == "POST" and path == "/api/auth/login":
            return 200, self.login(body, ctx)
        if method == "POST" and path == "/api/auth/forgot":
            return 200, self.forgot(body, ctx)
        if method == "POST" and path == "/api/auth/reset":
            return 200, self.reset_password(body, ctx)
        if method == "POST" and path == "/api/auth/verify/resend":
            user = self.require(user)
            if not self.limiter.allow(f"verify:{user['id']}", 3, 3600):
                raise HttpError(429, "a few verification mails are enough for one hour")
            if user.get("email_verified_at"):
                return 200, {"ok": True, "already_verified": True, "verification_sent": False}
            return 200, {"ok": True, "verification_sent": self.send_verification(user, ctx)}
        if method == "POST" and path == "/api/auth/verify":
            return 200, self.confirm_email(str(body.get("token") or ""), ctx)
        if method == "POST" and path == "/api/auth/logout":
            if ctx.get("token"):
                self.store.delete_session(auth.hash_token(ctx["token"]))
            ctx["clear_cookie"] = True
            return 200, {"ok": True}
        if method == "GET" and path == "/api/me":
            self.require(user)
            return 200, {"user": self.public_user(user)}

        # ---- projects
        if method == "GET" and path == "/api/projects":
            self.require(user)
            return 200, {"projects": self.store.projects(user["id"])}
        if method == "POST" and path == "/api/projects":
            self.require(user)
            return 200, self.create_project(user, body)
        match = re.fullmatch(r"/api/projects/([a-f0-9]{20})/members/([a-f0-9]{20})", path)
        if match:
            self.require(user)
            project = self.store.project(match.group(1), user["id"])
            if not project:
                raise HttpError(404, "no such project")
            if project.get("access") != "owner":
                raise HttpError(403, "only the owner can remove people")
            if method != "DELETE":
                raise HttpError(405, "method not allowed")
            if not self.store.remove_member(match.group(2), project["id"]):
                raise HttpError(404, "no such member")
            return 200, {"ok": True}

        match = re.fullmatch(r"/api/projects/([a-f0-9]{20})/members", path)
        if match:
            self.require(user)
            project = self.store.project(match.group(1), user["id"])
            if not project:
                raise HttpError(404, "no such project")
            if method == "GET":
                return 200, {"members": self.store.members(project["id"]),
                             "access": project.get("access", "owner")}
            if method != "POST":
                raise HttpError(405, "method not allowed")
            if project.get("access") != "owner":
                raise HttpError(403, "only the owner can invite")
            email = str(body.get("email") or "").strip().lower()
            if "@" not in email or len(email) < 5:
                raise HttpError(400, "an email address is required")
            role = "viewer" if str(body.get("role") or "viewer") != "commenter" else "commenter"
            # An owner can now make this address receive mail, so the limit is on the owner, not the address.
            if not self.limiter.allow(f"invite:{user['id']}", 30, 3600):
                raise HttpError(429, "that is a lot of invitations in an hour; try again later")
            member = self.store.add_member(project["id"], email, role, user["id"])
            self.store.event(user["id"], "member.invited", f"{project['id'][:8]} {email}")
            # An invitation nobody is told about is a row in a table, not an invitation.
            link = f"{ctx.get('base_url', '')}/#/p/{project['id']}"
            title = project.get("title") or project.get("idea") or "a plan"
            result = mail.send(email, f"{user['email']} invited you to review a plan",
                               mail.invite_message(user["email"], title, role, link))
            if result.get("mode") == "outbox":
                print(f"mail: invitation to {email} written to the outbox (no SMTP configured)")
            elif not result.get("sent"):
                print(f"mail: invitation to {email} not sent ({result.get('error', 'unknown')})")
            return 200, {"member": member,
                         "invite": {"sent": bool(result.get("sent")), "mode": result.get("mode")}}

        if path == "/api/account/export":
            self.require(user)
            if method != "GET":
                raise HttpError(405, "method not allowed")
            bundle = self.store.export_user(user["id"])
            bundle["exported_at"] = BUILD
            ctx["headers"] = {"Content-Disposition": 'attachment; filename="planner-account.json"'}
            return 200, bundle

        if path == "/api/account/sessions":
            self.require(user)
            if method != "GET":
                raise HttpError(405, "method not allowed")
            current = session_id(auth.hash_token(ctx.get("token") or ""))
            sessions = self.store.sessions_for(user["id"])
            for item in sessions:
                item["current"] = item["id"] == current
            return 200, {"sessions": sessions}

        if path == "/api/account/sessions/revoke-others":
            self.require(user)
            if method != "POST":
                raise HttpError(405, "method not allowed")
            keep = auth.hash_token(ctx.get("token") or "")
            count = self.store.revoke_other_sessions(user["id"], keep)
            if count:
                self.store.event(user["id"], "session.revoked", f"{count} other(s)")
            return 200, {"ok": True, "revoked": count}

        match = re.fullmatch(r"/api/account/sessions/([a-f0-9]{16})", path)
        if match:
            self.require(user)
            if method != "DELETE":
                raise HttpError(405, "method not allowed")
            current = session_id(auth.hash_token(ctx.get("token") or ""))
            is_current = match.group(1) == current
            if not self.store.revoke_session(user["id"], match.group(1)):
                raise HttpError(404, "no such session; it may already be signed out")
            if is_current:
                ctx["clear_cookie"] = True
            self.store.event(user["id"], "session.revoked", "current" if is_current else "other")
            return 200, {"ok": True, "current": is_current}

        if path == "/api/account/usage":
            self.require(user)
            if method != "GET":
                raise HttpError(405, "method not allowed")
            return 200, {"days": self.store.usage_days(user["id"]), "scope": "last 30 entries"}

        if path == "/api/account":
            self.require(user)
            if method != "DELETE":
                raise HttpError(405, "method not allowed")
            # A borrowed session must not be enough to destroy an account: the password is the proof.
            password = str(body.get("password") or "")
            stored = self.store.user(user["id"]) or {}
            if not auth.verify_password(password, stored.get("password") or ""):
                raise HttpError(403, "the password is wrong, so nothing was deleted")
            self.store.event(user["id"], "account.deleted", "self-serve")
            self.store.delete_user(user["id"])
            ctx["set_cookie"] = auth.clear_cookie()
            return 200, {"ok": True, "deleted": True}

        if path == "/api/account/email":
            self.require(user)
            if method != "POST":
                raise HttpError(405, "method not allowed")
            return 200, self.change_email(user, body, ctx)

        if path == "/api/account/password":
            self.require(user)
            if method != "POST":
                raise HttpError(405, "method not allowed")
            return 200, self.change_password(user, body, ctx)

        if method == "GET" and path == "/api/activity":
            self.require(user)
            limit = max(1, min(200, int(query.get("limit") or 50)))
            return 200, {"events": self.store.events_for(user["id"], limit)}

        match = re.fullmatch(r"/api/comments/([a-f0-9]{20})", path)
        if match:
            self.require(user)
            if method != "DELETE":
                raise HttpError(405, "method not allowed")
            if not self.store.delete_comment(match.group(1), user["id"]):
                raise HttpError(404, "no such comment, or not yours")
            return 200, {"ok": True}

        match = re.fullmatch(r"/api/projects/([a-f0-9]{20})/diff", path)
        if match:
            self.require(user)
            project = self.store.project(match.group(1), user["id"])
            if not project:
                raise HttpError(404, "no such project")
            if method != "GET":
                raise HttpError(405, "method not allowed")
            return 200, self.diff_versions(project, user, query)

        match = re.fullmatch(r"/api/projects/([a-f0-9]{20})", path)
        if match:
            self.require(user)
            return self.project_route(method, match.group(1), user, query, body)

        match = re.fullmatch(r"/api/share/([A-Za-z0-9_-]{16,64})/signoff", path)
        if match:
            if method != "POST":
                raise HttpError(405, "method not allowed")
            return 200, self.sign_off(match.group(1), body, ctx)
        match = re.fullmatch(r"/api/shares/([A-Za-z0-9_-]{16,64})/close", path)
        if match:
            self.require(user)
            if method != "POST":
                raise HttpError(405, "method not allowed")
            if not self.store.close_share(match.group(1), user["id"]):
                raise HttpError(404, "no such open link")
            self.store.event(user["id"], "share.closed", match.group(1)[:8])
            return 200, {"ok": True, "closed": True}

        match = re.fullmatch(r"/api/shares/([A-Za-z0-9_-]{16,64})", path)
        if match:
            self.require(user)
            if method != "DELETE":
                raise HttpError(405, "method not allowed")
            if not self.store.revoke_share(match.group(1), user["id"]):
                raise HttpError(404, "no such link")
            self.store.event(user["id"], "share.revoked", match.group(1)[:8])
            return 200, {"ok": True}

        match = re.fullmatch(r"/api/versions/([a-f0-9]{12,32})", path)
        if match:
            self.require(user)
            return self.version_route(method, match.group(1), user, query, body)
        match = re.fullmatch(r"/api/versions/([a-f0-9]{12,32})/sections/([a-z_]+)", path)
        if match:
            self.require(user)
            return self.rewrite_section(method, match.group(1), match.group(2), user, body)

        match = re.fullmatch(r"/api/versions/([a-f0-9]{12,32})/([a-z-]+)", path)
        if match:
            self.require(user)
            return self.version_subroute(method, match.group(1), match.group(2), user, query, body)

        match = re.fullmatch(r"/api/jobs/([a-f0-9]{12,32})", path)
        if match:
            self.require(user)
            job = self.store.job(match.group(1))
            if not job or job["user_id"] != user["id"]:
                raise HttpError(404, "no such job")
            return 200, {"job": job}

        # ---- billing (web only)
        if path.startswith("/api/billing/"):
            return self.billing_route(method, path, user, ctx, body)

        raise HttpError(404, f"no route {method} {path}")

    # ---------------------------------------------------------------- auth flow
    def register(self, body: dict, ctx: dict) -> dict:
        limit = int(os.environ.get("PLANNER_REGISTER_LIMIT", "6"))
        if not self.limiter.allow(f"register:{ctx.get('ip','')}", limit, 3600):
            raise HttpError(429, "too many accounts from here; try again later")
        try:
            email = auth.validate_email(body.get("email", ""))
            password = auth.validate_password(body.get("password") or "")
        except ValueError as error:
            raise HttpError(400, str(error)) from None
        if self.store.user_by_email(email):
            raise HttpError(409, "that email already has an account")
        user = self.store.create_user(email, auth.hash_password(password),
                                      credits=int(os.environ.get("PLANNER_FREE_CREDITS", "3")))
        self.store.event(user["id"], "signup", email)
        payload = self.start_session(user, ctx)
        # A mail server that is down must not lose the account that was just created.
        payload["verification_sent"] = self.send_verification(user, ctx)
        return payload

    def login(self, body: dict, ctx: dict) -> dict:
        email = (body.get("email") or "").strip().lower()
        key = f"login:{ctx.get('ip','')}:{email}"
        if not self.limiter.allow(key, 10, 900):
            raise HttpError(429, "too many attempts; wait fifteen minutes")
        user = self.store.user_by_email(email)
        if not user or not auth.verify_password(body.get("password") or "", user["password"]):
            raise HttpError(401, "email or password is wrong")
        self.limiter.reset(key)
        self.store.event(user["id"], "login", ctx.get("ip", ""))
        return self.start_session(user, ctx)

    def change_email(self, user: dict, body: dict, ctx: dict) -> dict:
        """The policy says an address can be corrected; this is where it happens."""
        stored = self.store.user(user["id"]) or {}
        if not auth.verify_password(str(body.get("password") or ""), stored.get("password") or ""):
            raise HttpError(403, "the password is wrong, so the address was not changed")
        try:
            email = auth.validate_email(body.get("email", ""))
        except ValueError as error:
            raise HttpError(400, str(error)) from None
        existing = self.store.user_by_email(email)
        if existing and existing["id"] != user["id"]:
            raise HttpError(409, "that address already has an account")
        if email == (stored.get("email") or "").lower():
            return {"ok": True, "email": email, "changed": False,
                    "email_verified": bool(stored.get("email_verified_at"))}
        self.store.set_email(user["id"], email)
        self.store.event(user["id"], "account.email", email)
        updated = self.store.user(user["id"]) or {}
        # The new address has to prove itself, or a typo would silently lock the account out of reset.
        sent = self.send_verification(updated, ctx)
        return {"ok": True, "email": email, "changed": True, "verification_sent": sent,
                "email_verified": False}

    def change_password(self, user: dict, body: dict, ctx: dict) -> dict:
        stored = self.store.user(user["id"]) or {}
        if not auth.verify_password(str(body.get("current_password") or ""), stored.get("password") or ""):
            raise HttpError(403, "the current password is wrong")
        try:
            password = auth.validate_password(str(body.get("password") or ""))
        except ValueError as error:
            raise HttpError(400, str(error)) from None
        if auth.verify_password(password, stored.get("password") or ""):
            raise HttpError(400, "the new password is the current one")
        self.store.set_password(user["id"], auth.hash_password(password))
        self.store.event(user["id"], "account.password", "changed")
        # Every session is gone, including this one: hand back a new one so the page stays usable.
        fresh = self.store.user(user["id"]) or user
        return {"ok": True, **self.start_session(fresh, ctx)}

    # ------------------------------------------------------- account recovery
    def send_verification(self, user: dict, ctx: dict) -> bool:
        token = self.store.create_token(user["id"], "verify", 7 * 24 * 3600)
        url = f"{ctx.get('base_url', '')}/api/auth/verify?token={token}"
        result = mail.send(user["email"], "Confirm your planner email", mail.verify_message(url))
        # Never the address, never the token: a reset link is a credential.
        if result.get("mode") == "outbox":
            print(f"mail: verification for user {user['id']} written to the outbox (no SMTP configured)")
        elif not result.get("sent"):
            print(f"mail: verification for user {user['id']} not sent ({result.get('error', 'unknown')})")
        return bool(result.get("sent"))

    def forgot(self, body: dict, ctx: dict) -> dict:
        """Always answers the same way. Whether an account exists is not this endpoint's business."""
        limit_ip = self.limiter.allow(f"forgot:{ctx.get('ip', '')}", 10, 3600)
        email = str(body.get("email") or "").strip().lower()
        if email:
            self.limiter.allow(f"forgot:mail:{email}", 3, 3600)
        if not limit_ip:
            raise HttpError(429, "too many reset requests from here; wait an hour")
        user = self.store.user_by_email(email) if email else None
        if user:
            token = self.store.create_token(user["id"], "reset", 30 * 60)
            url = f"{ctx.get('base_url', '')}/api/auth/reset?token={token}"
            name = (user["email"].split("@")[0] or "there")[:40]
            result = mail.send(user["email"], "Reset your planner password", mail.reset_message(name, url))
            self.store.event(user["id"], "auth.forgot", "sent" if result.get("sent") else "mail not sent")
            if result.get("mode") == "outbox":
                print(f"mail: reset for user {user['id']} written to the outbox (no SMTP configured)")
            elif not result.get("sent"):
                print(f"mail: reset for user {user['id']} not sent ({result.get('error', 'unknown')})")
        return {"ok": True}

    def reset_password(self, body: dict, ctx: dict) -> dict:
        if not self.limiter.allow(f"reset:{ctx.get('ip', '')}", 10, 900):
            raise HttpError(429, "too many attempts; wait fifteen minutes")
        token = str(body.get("token") or "")
        user = self.store.token_user("reset", token)
        if not user:
            raise HttpError(400, "this link is invalid or has expired; request a new one")
        try:
            password = auth.validate_password(str(body.get("password") or ""))
        except ValueError as error:
            raise HttpError(400, str(error)) from None
        # One call: sets the hash and ends every other session, including a borrowed one.
        self.store.set_password(user["id"], auth.hash_password(password))
        self.store.use_token(token, "reset")
        self.store.event(user["id"], "auth.reset", "password changed")
        ctx["clear_cookie"] = True
        return {"ok": True, "email": user["email"]}

    def confirm_email(self, token: str, ctx: dict) -> dict:
        user = self.store.token_user("verify", token)
        if not user:
            raise HttpError(400, "this confirmation link is invalid or has expired")
        self.store.set_email_verified(user["id"])
        self.store.use_token(token, "verify")
        self.store.event(user["id"], "auth.verified", "")
        return {"ok": True, "email": user["email"]}

    def verify_email_link(self, token: str) -> bool:
        """What the link in a mail actually does: a redirect a browser can follow."""
        user = self.store.token_user("verify", token)
        if not user:
            return False
        self.store.set_email_verified(user["id"])
        self.store.use_token(token, "verify")
        self.store.event(user["id"], "auth.verified", "")
        return True

    def reset_page(self, token: str, error: str = "") -> Tuple[int, str]:
        """The page the reset mail opens: a plain form, no JavaScript, no token in a URL fragment."""
        known = bool(self.store.token_user("reset", token))
        notice = ("" if known else
                  '<p class="notice">This link is invalid or has expired. '
                  '<a href="/">Ask for a new one</a>.</p>')
        if error:
            notice = f'<p class="notice">{html.escape(error, quote=True)}</p>'
        page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Reset your password — planner</title>
<link rel="stylesheet" href="/styles.css">
</head><body class="auth-page">
<main class="card narrow">
  <h1>Reset your password</h1>
  {notice}
  {'<form method="post" action="/api/auth/reset">' + f'<input type="hidden" name="token" value="{html.escape(token, quote=True)}">' if known else '<form>'}
    <label for="password">New password</label>
    <input id="password" name="password" type="password" autocomplete="new-password" required minlength="10">
    <p class="fine">At least 10 characters. Every other signed-in session ends when this succeeds.</p>
    <button class="btn primary" type="submit" {'disabled' if not known else ''}>Set the new password</button>
  </form>
</main></body></html>"""
        return (200 if known else 410), page

    def reset_done_page(self) -> str:
        return """<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Password changed — planner</title>
<link rel="stylesheet" href="/styles.css">
</head><body class="auth-page">
<main class="card narrow">
  <h1>Password changed</h1>
  <p>Every other session has been signed out. <a href="/">Sign in with the new password</a>.</p>
</main></body></html>"""

    def start_session(self, user: dict, ctx: dict) -> dict:
        token, hashed = auth.new_session()
        self.store.create_session(hashed, user["id"], auth.expiry(), ctx.get("ip", ""), ctx.get("agent", ""))
        ctx["set_cookie"] = auth.cookie_header(token, secure=ctx.get("https", False))
        return {"user": self.public_user(user)}

    def require(self, user: Optional[dict]) -> dict:
        if not user:
            raise HttpError(401, "sign in to continue")
        return user

    # ------------------------------------------------------------------ projects
    def create_project(self, user: dict, body: dict) -> dict:
        idea = (body.get("idea") or "").strip()
        if len(idea.split()) < 3:
            raise HttpError(400, "describe the app in a sentence: what it does and who for")
        if len(idea) > 600:
            raise HttpError(400, "keep the description under 600 characters")
        if len(self.store.projects(user["id"])) >= MAX_PROJECTS:
            raise HttpError(400, f"the limit is {MAX_PROJECTS} projects; archive one first")
        answers = self.clean_answers(body.get("answers") or {})
        project = self.store.create_project(user["id"], idea, answers)
        self.store.event(user["id"], "project", project["id"])
        return {"project": project}

    def clean_answers(self, answers: Any) -> dict:
        """Reject wrong answers loudly. A silently dropped answer is a silently wrong plan."""
        if not isinstance(answers, dict):
            raise HttpError(400, "answers must be an object")
        known = {question["id"]: question for question in self.planner.questions}
        clean = {}
        for key, value in answers.items():
            question = known.get(str(key))
            if not question:
                raise HttpError(400, f"unknown question {key!r}")
            allowed = [option["value"] for option in question["options"]]
            if str(value) not in allowed:
                raise HttpError(400, f"{key}={value!r} is not an option; choose one of {', '.join(allowed)}")
            clean[str(key)] = str(value)
        return clean

    def project_route(self, method: str, project_id: str, user: dict, query: dict, body: dict):
        project = self.store.project(project_id, user["id"])
        if not project:
            raise HttpError(404, "no such project")
        if method == "GET":
            versions = self.store.versions(project_id)
            latest = self.store.version(versions[0]["id"]) if versions else None
            return 200, {"project": project, "versions": versions,
                         "latest": self.version_summary(latest) if latest else None}
        if method == "DELETE":
            if project.get("access") != "owner":
                raise HttpError(403, "only the owner can delete this project")
            self.store.delete_project(project_id, user["id"])
            return 200, {"ok": True}
        if method == "POST":
            if project.get("access") != "owner":
                raise HttpError(403, "only the owner can generate versions of this plan")
            action = query.get("action", "generate")
            if action == "generate":
                return 200, self.start_generation(project, user, body)
            raise HttpError(400, f"unknown action {action!r}")
        raise HttpError(405, "method not allowed")

    def start_generation(self, project: dict, user: dict, body: dict) -> dict:
        if not self.limiter.allow(f"generate:{user['id']}", 8, 600):
            raise HttpError(429, "slow down: eight generations per ten minutes")
        if len(self.store.versions(project["id"])) >= MAX_VERSIONS:
            raise HttpError(400, f"this project has {MAX_VERSIONS} versions; start a new project")
        answers = self.clean_answers(body.get("answers") if isinstance(body.get("answers"), dict)
                                     else json.loads(project["answers"] or "{}"))
        notes = str(body.get("notes") or "")[:2000]
        entitlements = self.entitlements(user)
        want_model = bool(self.model.available and body.get("use_model", True))
        reason = ""
        if not self.model.available:
            reason = "no model is configured on this server, so this plan is a framework draft"
        elif want_model and not entitlements["can_compose_with_model"]:
            want_model = False
            reason = "no AI credits left — this plan is a framework draft"
        elif not want_model:
            reason = "AI composition was switched off for this plan"
        self.store.touch_project(project["id"], answers)
        job = self.store.create_job(user["id"], project["id"])
        self.store.event(user["id"], "generate", f"{project['id']} model={want_model}")
        thread = threading.Thread(target=self.run_job,
                                  args=(job["id"], user["id"], project, answers, notes, want_model, reason),
                                  daemon=True)
        thread.start()
        return {"job": job, "model_requested": want_model, "reason": reason}

    def run_job(self, job_id: str, user_id: int, project: dict, answers: dict, notes: str,
                want_model: bool, reason: str) -> None:
        def stage(name: str, detail: str = "") -> None:
            self.store.update_job(job_id, status="running", stage=name, detail=detail[:300])

        try:
            stage("engine", "deciding which of the 72 areas apply")
            plan = self.planner.plan(project["idea"], answers)
            stage("composing", "writing the plan with " + (self.model.name if want_model else "the framework"))

            def progress(section: str, index: int, count: int) -> None:
                label = section.replace("_", " ")
                if index:
                    stage("composing", f"section {index} of {count} · {label}")
                else:
                    stage("composing", f"one pass · {label}")

            model = self.model if want_model else None
            composed = compose(project["idea"], plan, self.planner.areas, model, notes,
                               progress=progress if want_model else None)
            meta = dict(composed["meta"])
            meta["notes"] = notes
            if reason:
                meta["warnings"] = list(meta.get("warnings") or []) + [reason]
                meta.setdefault("degraded", True)
            stage("saving", "storing version")
            version = self.store.add_version(project["id"], plan, composed["sections"], meta, answers)
            if meta.get("source") in ("model", "mixed"):
                user = self.store.user(user_id)
                if user:
                    auth.spend_credit(self.store, user)
            self.store.touch_project(project["id"])
            self.store.bump_usage(user_id, "plan")
            self.store.update_job(job_id, status="done", stage="finished", version_id=version["id"],
                                  detail=f"version {version['number']}")
        except Exception as error:  # noqa: BLE001 - a failed job must never kill the process
            traceback.print_exc()
            self.store.update_job(job_id, status="error", stage="failed", error=str(error)[:400])

    def diff_versions(self, project: dict, user: dict, query: dict) -> dict:
        a, b = query.get("a", ""), query.get("b", "")
        old, new = self.store.version(a, user["id"]), self.store.version(b, user["id"])
        if not old or not new:
            raise HttpError(404, "one of those versions does not exist")
        if old["project_id"] != project["id"] or new["project_id"] != project["id"]:
            raise HttpError(400, "those versions belong to another project")
        result = diff(json.loads(old["plan"]), json.loads(new["plan"]),
                      old_label=f"v{old['number']}", new_label=f"v{new['number']}")
        return {"diff": result, "markdown": render_diff(result, self.planner.areas)}

    def version_summary(self, version: Optional[dict]) -> Optional[dict]:
        if not version:
            return None
        plan = json.loads(version["plan"])
        composed = json.loads(version["composed"])
        meta = json.loads(version["meta"] or "{}")
        return {"id": version["id"], "number": version["number"], "created_at": version["created_at"],
                "title": composed.get("summary", {}).get("title") or plan["idea"],
                "one_liner": composed.get("summary", {}).get("one_liner", ""),
                "profile": plan["profile"]["card"], "archetype": plan["archetype"]["name"],
                "counts": plan["counts"], "source": meta.get("source"), "model": meta.get("model", ""),
                "degraded": meta.get("degraded", False), "warnings": meta.get("warnings", []),
                "sections": {key: key in composed and bool(composed[key]) for key in SECTIONS}}

    def version_route(self, method: str, version_id: str, user: dict, query: dict, body: dict):
        version = self.store.version(version_id, user["id"])
        if not version:
            raise HttpError(404, "no such plan")
        if method == "DELETE":
            raise HttpError(405, "versions are kept as history")
        if method != "GET":
            raise HttpError(405, "method not allowed")
        plan = json.loads(version["plan"])
        composed = json.loads(version["composed"])
        meta = json.loads(version["meta"] or "{}")
        project = self.store.project(version["project_id"], user["id"]) or {}
        return 200, {"version": {**self.version_summary(version)},
                     "plan": plan, "composed": composed, "meta": meta,
                     "questions": self.planner.questions, "areas": self.planner.areas,
                     "access": project.get("access", "owner"),
                     "project": {key: project.get(key) for key in ("id", "title", "user_id", "access")}}

    def version_subroute(self, method: str, version_id: str, action: str, user: dict,
                         query: dict, body: dict):
        version = self.store.version(version_id, user["id"])
        if not version:
            raise HttpError(404, "no such plan")
        access = (self.store.project(version["project_id"], user["id"]) or {}).get("access", "owner")
        ctx_access = {"access": access, "owner": access == "owner"}
        plan = json.loads(version["plan"])
        if action == "markdown" and method == "GET":
            composed = json.loads(version["composed"])
            meta = json.loads(version["meta"] or "{}")
            return 200, {"markdown": render_document(plan, composed, meta, self.planner.areas)}
        if action == "review" and method == "GET" and query.get("template") == "1":
            return 200, {"register": register_template(plan)}
        if action == "issues" and method == "GET":
            fmt = (query.get("format") or "json").lower()
            if fmt not in ("json", "csv", "md"):
                raise HttpError(400, "format must be json, csv or md")
            items = issue_export.issues(plan, self.planner.areas, plan_id=version["id"],
                                        include_unknowns=query.get("unknowns") in ("1", "true"))
            content = {"json": issue_export.render_json, "csv": issue_export.render_csv,
                       "md": lambda rows: issue_export.render_markdown(rows, plan)}[fmt](items)
            return 200, {"format": fmt, "count": len(items), "content": content,
                         "filename": f"plan-issues.{'md' if fmt == 'md' else fmt}"}
        if action == "stack" and method == "GET":
            report = stack_export.recommend(plan, self.planner.areas,
                                            limit=max(1, min(6, int(query.get("limit") or 3))),
                                            permissive_only=query.get("permissive") in ("1", "true"))
            return 200, {"stack": report, "markdown": stack_export.render_markdown(report)}
        if action in ("clarify", "variants", "share") and method in ("POST", "DELETE") and not ctx_access["owner"]:
            raise HttpError(403, "only the owner can change this plan; you can read and comment")
        if action == "variants":
            if method != "POST":
                raise HttpError(405, "method not allowed")
            return 200, self.variants(version, plan, user, body)
        if action == "share":
            self.require(user)
            if method == "GET":
                return 200, {"shares": [
                    {"token": item["token"], "url": f"/s/{item['token']}", "label": item["label"],
                     "signoff": bool(item["signoff"]), "revoked": bool(item["revoked"]),
                     "opens": item["opens"], "created_at": item["created_at"],
                     "last_opened_at": item["last_opened_at"], "signoffs": item["signoffs"],
                     "expires_at": item["expires_at"], "closed_at": item["closed_at"],
                     "state": item["state"]}
                    for item in self.store.shares_for(version["id"], user["id"])]}
            if method != "POST":
                raise HttpError(405, "method not allowed")
            if not self.limiter.allow(f"share:{user['id']}", 30, 3600):
                raise HttpError(429, "too many links; wait a little")
            try:
                days = int(body.get("days", 30))
            except (TypeError, ValueError):
                raise HttpError(400, "days must be a whole number") from None
            if not 0 <= days <= 365:
                raise HttpError(400, "a link can last between 0 (today) and 365 days")
            record = self.store.create_share(version["id"], user["id"],
                                             label=str(body.get("label") or "")[:80],
                                             signoff=bool(body.get("signoff")), days=days)
            self.store.event(user["id"], "share.created", f"{version['id']}:{record['token'][:8]}")
            return 200, {"share": {"token": record["token"], "url": f"/s/{record['token']}",
                                   "label": record["label"], "signoff": bool(record["signoff"]),
                                   "created_at": record["created_at"], "signoffs": [],
                                   "expires_at": record["expires_at"], "state": "open"}}
        if action == "clarify":
            if method != "POST":
                raise HttpError(405, "method not allowed")
            return 200, self.clarify_version(version, plan, force=bool(query.get("refresh")))
        if action == "review" and method == "POST":
            register = body.get("register") or {}
            result = review(plan, register, today=body.get("today"))
            # The register is what makes the plan checkable later: keep it with the version, so the
            # digest and the next reader see the same evidence rather than a blank template.
            self.store.merge_version_meta(version["id"], {"register": register})
            return 200, {"review": result, "markdown": render_review(result), "saved": True}
        if action == "ask" and method == "POST":
            if not self.limiter.allow(f"ask:{user['id']}", 60, 600):
                raise HttpError(429, "too many questions; wait a minute")
            question = str(body.get("question") or "").strip()
            if len(question) < 3:
                raise HttpError(400, "ask a question about this plan")
            from planner.ask import ask as ask_plan
            composed = json.loads(version["composed"] or "{}")
            self.store.bump_usage(user["id"], "ask")
            return 200, ask_plan(plan, composed, question[:300], areas=self.planner.areas)
        if action == "skills" and method == "GET":
            from planner.skills import for_plan
            return 200, for_plan(plan, self.planner.areas, limit=5)
        if action == "comments":
            return 200, self.comments(version, user, method, body)
        if action == "compliance" and method == "GET":
            composed = json.loads(version["composed"] or "{}")
            return 200, compliance_pack(plan, composed, today=query.get("today"),
                                        areas=self.planner.areas)
        if action == "digest" and method == "GET":
            return 200, self.digest(version, plan, user, query)
        raise HttpError(404, f"no action {action}")

    def digest(self, version: dict, plan: dict, user: dict, query: dict) -> dict:
        """The living plan: what is stale, what is due, what moved, and who has read it."""
        meta = json.loads(version["meta"] or "{}")
        register = meta.get("register") or {}
        shares = self.store.shares_for(version["id"], user["id"])
        signoffs = [sign for share in shares for sign in share["signoffs"]]
        previous = None
        older = [item for item in self.store.versions(version["project_id"]) if item["number"] < version["number"]]
        if older:
            older_version = self.store.version(older[0]["id"])
            if older_version:
                previous = json.loads(older_version["plan"])
        data = build_digest(plan, register, today=query.get("today"), previous=previous,
                            signoffs=signoffs, areas=self.planner.areas)
        return {"digest": data, "markdown": render_digest(data)}

    def comments(self, version: dict, user: dict, method: str, body: dict) -> dict:
        """Discussion on a version, by the people the project was shared with."""
        self.require(user)
        if method == "GET":
            return {"comments": self.store.comments(version["id"])}
        if method != "POST":
            raise HttpError(405, "method not allowed")
        if not self.limiter.allow(f"comment:{user['id']}", 40, 600):
            raise HttpError(429, "too many comments; wait a minute")
        text = str(body.get("body") or "").strip()
        if len(text) < 2:
            raise HttpError(400, "say something")
        comment = self.store.add_comment(version["id"], version["project_id"], user["id"],
                                         user.get("email", ""), text, str(body.get("area") or "")[:8])
        self.store.event(user["id"], "comment.added", f"v{version['number']}: {comment['area'] or 'plan'}")
        project = self.store.project(version["project_id"], user["id"]) or {}
        owner_id = project.get("user_id")
        if owner_id and owner_id != user["id"]:
            # The owner should see a teammate's comment without asking: it is part of the plan's record.
            self.store.event(owner_id, "comment.added",
                             f"{user.get('email', 'someone')} on v{version['number']}")
        return {"comment": comment}

    def share_page_html(self, token: str, *, signed: bool = False, error: str = "") -> Tuple[int, str]:
        """The page a client opens. Server-rendered, no account, no script, nothing editable."""
        record = self.store.share(token)
        state = self.store.share_state(record or {})
        if not record or state != "open":
            reason = {"expired": "This link expired. Ask whoever sent it for a fresh one.",
                      "closed": "Whoever shared this plan closed the link.",
                      "revoked": "This link was revoked."}.get(state, "It never existed.")
            return 410 if state in ("expired", "closed") else 404, (
                "<!doctype html><meta charset='utf-8'><title>Link closed</title>"
                "<main style='font:16px/1.6 system-ui;max-width:38rem;margin:15vh auto;padding:0 22px'>"
                f"<h1>This link is closed</h1><p>{reason}</p></main>")
        plan = json.loads(record["plan"])
        composed = json.loads(record["composed"] or "{}")
        meta = json.loads(record["meta"] or "{}")
        markdown = render_document(plan, composed, meta, self.planner.areas)
        signoffs = self.store.signoffs_for(token)
        message = ""
        if signed:
            message = "Your decision is recorded against this version."
        if error:
            message = error
        self.store.touch_share(token)
        # The form stays available after someone signs: several people sign one version, and each
        # decision is its own record. The message says the last one was saved, not that the page is done.
        return 200, share_page.render(token, record, plan, markdown, signoffs,
                                      can_sign=bool(record["signoff"]), message=message)

    def sign_off(self, token: str, body: dict, ctx: dict) -> dict:
        """A reader's decision, recorded. Public by design: the link is the credential."""
        if not self.limiter.allow(f"sign:{ctx.get('ip', '')}", 20, 3600):
            raise HttpError(429, "too many attempts; wait a little")
        record = self.store.share(token)
        state = self.store.share_state(record or {})
        if not record or state == "revoked":
            raise HttpError(404, "no such link")
        if state != "open":
            raise HttpError(410, f"this link is {state}; ask for a current one")
        if not record["signoff"]:
            raise HttpError(403, "this link does not accept sign-off")
        name = str(body.get("name") or "").strip()
        decision = str(body.get("decision") or "").strip().lower()
        if len(name) < 2:
            raise HttpError(400, "a name is required — it is the record")
        if decision not in ("approve", "changes"):
            raise HttpError(400, "decision must be approve or changes")
        saved = self.store.add_signoff(token, record["version_id"], name,
                                      str(body.get("role") or "").strip(), decision,
                                      str(body.get("note") or "").strip(), ctx.get("ip", ""),
                                      str(body.get("email") or "").strip())
        self.store.event(record["user_id"], "signoff.recorded",
                         f"v{record['number']} {decision} by {name[:40]}")
        return {"signoff": {key: saved[key] for key in ("name", "role", "decision", "note", "created_at", "email")},
                "version": record["number"]}

    def variants(self, version: dict, plan: dict, user: dict, body: dict) -> dict:
        """The plan computed under other answers, diffed. Deterministic, so it costs nothing."""
        if not self.limiter.allow(f"variants:{user['id']}", 60, 600):
            raise HttpError(429, "too many comparisons; wait a minute")
        raw = body.get("variants")
        if not isinstance(raw, list) or not raw:
            raise HttpError(400, "send {variants: [{name?, answers}]}")
        if len(raw) > 3:
            raise HttpError(400, "at most three variants at a time")
        try:
            base_answers = json.loads(version["answers"] or "{}")
        except json.JSONDecodeError:
            base_answers = {}
        deltas = []
        for index, item in enumerate(raw, start=1):
            if not isinstance(item, dict):
                raise HttpError(400, "each variant is {name?, answers}")
            answers = self.clean_answers(item.get("answers") or {})
            merged = {**base_answers, **answers}
            try:
                variant_plan = self.planner.plan(plan["idea"], merged)
            except ValueError as error:
                raise HttpError(400, str(error)) from None
            deltas.append(compare_variants(plan, variant_plan, self.planner.areas,
                                           name=str(item.get("name") or f"variant {index}")[:80]))
        return {"variants": deltas, "markdown": render_variants(deltas, base_label=f"v{version['number']}"),
                "note": "No model is involved: this is the same engine under different answers."}

    def clarify_version(self, version: dict, plan: dict, force: bool = False) -> dict:
        """What the plan still needs from you. Cached in the version: asking twice is one call."""
        meta = json.loads(version["meta"] or "{}")
        cached = meta.get("clarifications")
        if cached and not force:
            return {"clarifications": cached, "cached": True}
        model = self.model if self.model.available else None
        try:
            result = clarify(plan["idea"], plan, self.planner.areas, model,
                             questions=self.planner.questions)
        except ModelError as error:  # a model that cannot be asked is not a dead end
            result = clarify(plan["idea"], plan, self.planner.areas, None,
                             questions=self.planner.questions)
            result["note"] = f"the model could not be asked ({error}); these come from the plan itself"
        self.store.merge_version_meta(version["id"], {"clarifications": result})
        return {"clarifications": result, "cached": False}

    def rewrite_section(self, method: str, version_id: str, key: str, user: dict, body: dict):
        """Rewrite one section into a *new* version: the old plan stays, so the change can be diffed."""
        if method != "POST":
            raise HttpError(405, "method not allowed")
        if key not in SECTIONS:
            raise HttpError(400, f"unknown section {key!r}")
        version = self.store.version(version_id, user["id"])
        if not version:
            raise HttpError(404, "no such plan")
        if (self.store.project(version["project_id"], user["id"]) or {}).get("access") != "owner":
            raise HttpError(403, "only the owner can rewrite a section; you can read and comment")
        if not self.model.available:
            raise HttpError(409, "no model is configured on this server, so there is nothing to rewrite "
                                 "with — these sections are the framework's own wording")
        if not self.limiter.allow(f"rewrite:{user['id']}", 20, 600):
            raise HttpError(429, "too many rewrites in ten minutes; the plan will still be here")

        entitlements = self.entitlements(user)
        if not entitlements["can_compose_with_model"]:
            raise HttpError(402, "this account has no AI plans left; upgrade to rewrite sections")
        if entitlements["credits"] <= 0:
            raise HttpError(402, "no credits left; upgrade to rewrite sections")

        plan = json.loads(version["plan"])
        sections = json.loads(version["composed"])
        meta = json.loads(version["meta"] or "{}")
        notes = str(meta.get("notes") or "")
        try:
            result = compose_section(plan["idea"], plan, self.planner.areas, self.model, key, notes)
        except ModelError as error:
            raise HttpError(502, f"the model could not rewrite {key}: {error}") from None
        if not result.get("content"):
            raise HttpError(502, f"the model returned nothing usable for {key}; the plan is unchanged")

        sections[key] = result["content"]
        provenance = dict(meta.get("sections") or {})
        provenance[key] = "model"
        meta["sections"] = provenance
        meta["source"] = "model" if all(value == "model" for value in provenance.values()) else "mixed"
        meta["model"], meta["provider"] = self.model.name, self.model.provider
        meta["usage"] = self.model.usage.as_dict()
        meta["warnings"] = (result.get("warnings") or [])[:20]
        history = list(meta.get("rewritten") or [])
        history.append({"section": key, "at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                        "version": version["number"]})
        meta["rewritten"] = history[-20:]

        new_version = self.store.add_version(version["project_id"], plan, sections, meta,
                                             json.loads(version["answers"] or "{}"))
        refreshed = self.store.user(user["id"])
        if refreshed:
            auth.spend_credit(self.store, refreshed)
        self.store.bump_usage(user["id"], "rewrite")
        self.store.event(user["id"], "rewrite", f"{version_id} {key}")
        return 200, {"version": self.version_summary(new_version), "section": key,
                     "warnings": meta["warnings"], "model": self.model.name}

    # ------------------------------------------------------------------- billing
    def billing_route(self, method: str, path: str, user: Optional[dict], ctx: dict, body: dict):
        if path == "/api/billing/plans" and method == "GET":
            return 200, {"plans": billing.public_plans(), "billing": billing.config()}
        if path == "/api/billing/webhook" and method == "POST":
            return 200, self.webhook(body, ctx)

        # Everything below is a purchase path: web only, by store policy and by design.
        if ctx.get("android"):
            raise HttpError(403, "payments are made on the web, not in the app")
        self.require(user)
        if path == "/api/billing/checkout" and method == "POST":
            return 200, billing.create_checkout(user, billing.success_url(ctx["base_url"]),
                                                billing.cancel_url(ctx["base_url"]))
        if path == "/api/billing/portal" and method == "POST":
            raise HttpError(501, "the Stripe billing portal is not configured on this deployment")
        if path == "/api/billing/dev-upgrade" and method == "POST":
            settings = billing.config()
            if not settings["dev_upgrade"]:
                raise HttpError(403, "test upgrades are not enabled on this deployment")
            self.store.set_subscription(user["id"], "pro", "active (test)")
            self.store.event(user["id"], "billing", "test upgrade")
            return 200, {"user": self.public_user(self.store.user(user["id"]))}
        raise HttpError(404, f"no billing route {path}")

    def webhook(self, body: dict, ctx: dict) -> dict:
        raw = ctx.get("raw_body") or b""
        secret = (os.environ.get("STRIPE_WEBHOOK_SECRET") or "").strip()
        try:
            billing.verify_signature(raw, ctx.get("stripe_signature", ""), secret)
        except billing.BillingError as error:
            raise HttpError(400, f"signature check failed: {error}") from None
        outcome = billing.apply_event(self.store, body)
        return {"received": True, "outcome": outcome}


def serve(port: int = 8090, host: str = "0.0.0.0", db_path: Optional[str] = None,
          model: Optional[Model] = None) -> None:  # noqa: S104 - the preview proxy needs 0.0.0.0
    billing.guard_environment()
    store = Store(db_path) if db_path else Store()
    Handler.app = App(store, model)
    httpd = ThreadingHTTPServer((host, port), Handler)
    httpd.daemon_threads = True
    settings = billing.config()
    print(f"app planner on http://{host}:{port}  ·  model: "
          f"{Handler.app.model.describe()['model'] or 'none (framework drafts)'}  ·  payments: {settings['mode']}")
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        httpd.shutdown()


def main(argv: Optional[list] = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(prog="planner serve", description="Serve the planner product")
    parser.add_argument("--port", type=int, default=int(os.environ.get("PORT", 8090)))
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--db", default=None, help="SQLite path (default: planner-data/planner.db)")
    args = parser.parse_args(argv)
    serve(args.port, args.host, args.db)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
