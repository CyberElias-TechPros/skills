"""Transactional mail: one function, no template engine, and one rule about failures.

Two modes:

- **SMTP** when `PLANNER_SMTP_HOST` is set (`PLANNER_SMTP_PORT`, `PLANNER_SMTP_USER`,
  `PLANNER_SMTP_PASSWORD`, `PLANNER_SMTP_TLS=starttls|ssl|none`, `PLANNER_MAIL_FROM`).
- **Outbox** otherwise: the message is written to `PLANNER_MAIL_DIR` (default `planner-data/outbox`)
  as a `.eml` file and a line says so. That is how a laptop and the test suite see the token without
  a mail account, and it is deliberately inside the gitignored data directory.

`send()` never raises. A password-reset endpoint that fails differently when the mail server is down
is an account-existence oracle, and a mail outage must not become a 500 page.
"""
from __future__ import annotations

import os
import smtplib
import uuid
from datetime import datetime, timezone
import ssl
from email.message import EmailMessage
from email.utils import formatdate, make_msgid
from typing import Dict

DEFAULT_OUTBOX = os.path.join(
    os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "planner-data", "outbox")


def configured() -> bool:
    return bool((os.environ.get("PLANNER_SMTP_HOST") or "").strip())


def _outbox_dir() -> str:
    return os.environ.get("PLANNER_MAIL_DIR") or DEFAULT_OUTBOX


def _message(to: str, subject: str, text: str) -> EmailMessage:
    message = EmailMessage()
    message["From"] = (os.environ.get("PLANNER_MAIL_FROM") or "no-reply@localhost").strip()
    message["To"] = to
    message["Subject"] = subject
    message["Date"] = formatdate(localtime=False)
    message["Message-ID"] = make_msgid(domain="planner.local")
    message.set_content(text)
    return message


def send(to: str, subject: str, text: str) -> Dict[str, object]:
    """Best effort, never an exception. The caller decides what to tell the user."""
    message = _message(to, subject, text)
    if not configured():
        outbox = _outbox_dir()
        try:
            os.makedirs(outbox, exist_ok=True)
            stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")
            path = os.path.join(outbox, f"{stamp}-{uuid.uuid4().hex[:8]}.eml")
            with open(path, "wb") as handle:
                handle.write(message.as_bytes())
            return {"sent": False, "mode": "outbox", "path": path}
        except OSError as error:  # pragma: no cover - a read-only data directory
            return {"sent": False, "mode": "outbox", "error": str(error)}

    host = os.environ["PLANNER_SMTP_HOST"].strip()
    port = int(os.environ.get("PLANNER_SMTP_PORT") or 587)
    user = (os.environ.get("PLANNER_SMTP_USER") or "").strip()
    password = os.environ.get("PLANNER_SMTP_PASSWORD") or ""
    mode = (os.environ.get("PLANNER_SMTP_TLS") or ("ssl" if port == 465 else "starttls")).lower()
    try:
        if mode == "ssl":
            client: smtplib.SMTP = smtplib.SMTP_SSL(host, port, timeout=15, context=ssl.create_default_context())
        else:
            client = smtplib.SMTP(host, port, timeout=15)
        try:
            if mode == "starttls":
                client.starttls(context=ssl.create_default_context())
            if user:
                client.login(user, password)
            client.send_message(message)
        finally:
            client.quit()
        return {"sent": True, "mode": "smtp"}
    except (OSError, smtplib.SMTPException) as error:
        # Do not put the address or the body in the log: a reset link is a credential.
        return {"sent": False, "mode": "smtp", "error": type(error).__name__}


def reset_message(name: str, url: str) -> str:
    return (
        f"Hello {name},\n\n"
        "Someone asked to reset the password for this planner account. If it was you, open this link:\n\n"
        f"{url}\n\n"
        "The link works once and expires in 30 minutes. If it was not you, ignore this message: your\n"
        "password has not changed.\n"
    )


def invite_message(owner: str, project: str, role: str, url: str) -> str:
    return (
        f"{owner} invited you to review a plan: {project}\n\n"
        f"Open it here: {url}\n\n"
        f"You can read the plan and leave comments as a {role}. Create an account with this address\n"
        "if you do not have one — the invitation is matched to it. Nothing is installed and nothing\n"
        "else is shared with you.\n"
    )


def verify_message(url: str) -> str:
    return (
        "Confirm the email address on your planner account by opening this link:\n\n"
        f"{url}\n\n"
        "The link expires in seven days. Until it is confirmed the account still works; some mail may\n"
        "be held back. If you did not create an account, ignore this message.\n"
    )
