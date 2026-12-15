"""Payments, on the web only.

Stripe Checkout when it is configured, a clearly-labelled test mode when it is not, and nothing at all
inside the Android shell — the store policies forbid selling a subscription there, and the product
edition does not need to. Every entitlement change happens server-side, from a signed webhook.
"""
from __future__ import annotations

import contextlib
import hashlib
import hmac
import json
import os
import time
import urllib.parse
import urllib.request
from typing import Any, Dict

STRIPE_API = "https://api.stripe.com/v1"

DEPLOY_ENVIRONMENTS = ("prod", "production", "staging")


def guard_environment() -> None:
    """Refuse to start a deployable server with the test upgrade switch on.

    `PLANNER_ALLOW_DEV_BILLING=1` grants Pro without money. That is useful on a laptop and a
    privilege escalation anywhere else, so the process refuses to boot when it says it is deployed.
    """
    dev = (os.environ.get("PLANNER_ALLOW_DEV_BILLING") or "").strip() in ("1", "true", "yes")
    where = (os.environ.get("PLANNER_ENV") or "").strip().lower()
    if dev and where in DEPLOY_ENVIRONMENTS:
        raise SystemExit(
            f"PLANNER_ALLOW_DEV_BILLING is set and PLANNER_ENV says {where!r}: that combination would "
            "give away Pro on a deployed server. Unset the switch, or run with PLANNER_ENV=dev.")


def config() -> Dict[str, Any]:
    key = (os.environ.get("STRIPE_SECRET_KEY") or "").strip()
    price = (os.environ.get("STRIPE_PRICE_ID") or "").strip()
    secret = (os.environ.get("STRIPE_WEBHOOK_SECRET") or "").strip()
    amount = int(os.environ.get("PLANNER_PRICE_AMOUNT") or 1200)
    currency = (os.environ.get("PLANNER_PRICE_CURRENCY") or "usd").lower()
    dev = (os.environ.get("PLANNER_ALLOW_DEV_BILLING") or "").strip() in ("1", "true", "yes")
    live = bool(key and price)
    return {
        "live": live,
        "dev_upgrade": dev and not live,
        "webhook_configured": bool(secret),
        "price": {"amount": amount, "currency": currency,
                  "display": f"{amount / 100:.0f} {currency.upper()}"},
        "product": "AI Skills Pro",
        "interval": "month",
        # Says what is true rather than implying a paid conversion path that does not exist yet.
        "mode": "live" if live else ("test" if dev else "unconfigured"),
    }


def public_plans() -> list:
    price = config()["price"]
    return [
        {"id": "free", "name": "Free", "price": "0", "interval": "",
         "features": ["3 AI-written plans", "Unlimited framework drafts", "Full plan exports",
                      "Gate review and plan diff"], "cta": "Start free"},
        {"id": "pro", "name": "Pro", "price": price["display"], "interval": "month",
         "features": ["Unlimited AI-written plans", "Section regeneration",
                      "Evidence registers and gate reviews", "Version history and diffs",
                      "Priority composition queue"], "cta": "Upgrade on the web"},
    ]


class BillingError(RuntimeError):
    pass


def _stripe_post(path: str, form: Dict[str, str], key: str, timeout: int = 30) -> Dict[str, Any]:
    body = urllib.parse.urlencode(form).encode()
    request = urllib.request.Request(
        f"{STRIPE_API}{path}", data=body,
        headers={"Authorization": f"Bearer {key}", "Content-Type": "application/x-www-form-urlencoded"},
        method="POST")
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return json.loads(response.read().decode())
    except urllib.error.HTTPError as error:
        detail = ""
        with contextlib.suppress(Exception):  # pragma: no cover
            detail = json.loads(error.read().decode()).get("error", {}).get("message", "")
        raise BillingError(f"Stripe refused the request ({error.code}){': ' + detail if detail else ''}") from None
    except (urllib.error.URLError, TimeoutError) as error:
        raise BillingError(f"Stripe could not be reached: {error}") from None


def create_checkout(user: dict, success_url: str, cancel_url: str) -> Dict[str, str]:
    settings = config()
    if not settings["live"]:
        raise BillingError("payments are not configured on this deployment")
    key = os.environ["STRIPE_SECRET_KEY"].strip()
    price = os.environ["STRIPE_PRICE_ID"].strip()
    form = {
        "mode": "subscription",
        "line_items[0][price]": price,
        "line_items[0][quantity]": "1",
        "success_url": success_url,
        "cancel_url": cancel_url,
        "client_reference_id": str(user["id"]),
        "customer_email": user["email"],
        "allow_promotion_codes": "true",
        "subscription_data[metadata][user_id]": str(user["id"]),
    }
    if user.get("stripe_customer"):
        form["customer"] = user["stripe_customer"]
    session = _stripe_post("/checkout/sessions", form, key)
    return {"url": session.get("url", ""), "id": session.get("id", "")}


def verify_signature(payload: bytes, header: str, secret: str, tolerance: int = 300) -> None:
    """The only thing that may change an entitlement, verified exactly as Stripe documents it."""
    if not secret:
        raise BillingError("no webhook secret is configured")
    parts = dict(chunk.split("=", 1) for chunk in (header or "").split(",") if "=" in chunk)
    timestamp, signatures = parts.get("t"), [v for k, v in
                                             [(c.split("=", 1)[0], c.split("=", 1)[1])
                                              for c in (header or "").split(",") if "=" in c] if k == "v1"]
    if not timestamp or not signatures:
        raise BillingError("malformed signature header")
    if abs(time.time() - int(timestamp)) > tolerance:
        raise BillingError("signature timestamp is outside the tolerance window")
    expected = hmac.new(secret.encode(), f"{timestamp}.".encode() + payload, hashlib.sha256).hexdigest()
    if not any(hmac.compare_digest(expected, signature) for signature in signatures):
        raise BillingError("signature does not match")


def apply_event(store, event: Dict[str, Any]) -> str:
    """Idempotent: the same event id twice changes nothing twice."""
    event_id = str(event.get("id") or "")
    kind = str(event.get("type") or "")
    if event_id and store.webhook_seen(event_id, kind, json.dumps(event)[:20000]):
        return "already handled"
    data = (event.get("data") or {}).get("object") or {}
    status = data.get("status") or ""
    user = None

    if kind == "checkout.session.completed":
        user_id = data.get("client_reference_id") or (data.get("metadata") or {}).get("user_id")
        if not user_id:
            return "no user reference on the session"
        user = store.user(int(user_id))
        if user:
            store.set_subscription(user["id"], "pro", "active",
                                   customer=str(data.get("customer") or ""),
                                   subscription=str(data.get("subscription") or ""))
            store.event(user["id"], "billing", "checkout completed")
    elif kind.startswith("customer.subscription."):
        customer = str(data.get("customer") or "")
        user = store.user_by_customer(customer)
        if user:
            if kind == "customer.subscription.deleted" or status in ("canceled", "unpaid", "incomplete_expired"):
                store.set_subscription(user["id"], "free", status or "canceled")
            else:
                store.set_subscription(user["id"], "pro", status or "active",
                                       subscription=str(data.get("id") or ""))
            store.event(user["id"], "billing", f"{kind}: {status}")
    elif kind in ("charge.refunded", "charge.dispute.created", "charge.dispute.closed"):
        # Money went back. Whatever the subscription table says, the tier must not stay paid.
        customer = str(data.get("customer") or "")
        user = store.user_by_customer(customer)
        if user and (kind != "charge.dispute.closed" or status == "lost"):
            store.set_subscription(user["id"], "free", "refunded" if kind == "charge.refunded" else "disputed")
            store.event(user["id"], "billing", f"{kind}: {status or 'refunded'}")
    elif kind == "invoice.payment_succeeded":
        # A retried card that finally works puts a past-due account back without a support ticket.
        customer = str(data.get("customer") or "")
        user = store.user_by_customer(customer)
        subscription = data.get("subscription") or (data.get("parent") or {}).get("subscription_details", {}).get("subscription")
        if user and subscription and user.get("subscription_status") == "past_due":
            store.set_subscription(user["id"], "pro", "active", subscription=str(subscription))
            store.event(user["id"], "billing", "payment succeeded: reinstated")
    elif kind == "invoice.payment_failed":
        customer = str(data.get("customer") or "")
        user = store.user_by_customer(customer)
        if user:
            store.set_subscription(user["id"], "free", "past_due")
            store.event(user["id"], "billing", "payment failed")
    return f"{kind}: {'user ' + str(user['id']) if user else 'no matching user'}"


def success_url(base: str) -> str:
    return f"{base.rstrip('/')}/?billing=success"


def cancel_url(base: str) -> str:
    return f"{base.rstrip('/')}/?billing=cancelled"
