"""One definition of the headers every planner response carries.

Both servers import this: the product (`planner/product/transport.py`) and the playground
(`planner/web/server.py`). A header that exists in one and not the other is how a product gets a
different security posture on a staging URL.
"""
from __future__ import annotations

# The pages load only their own script and stylesheet. Style attributes are used in a couple of
# templates, hence 'unsafe-inline' for styles only; scripts have no inline exception at all.
CSP = (
    "default-src 'self'; "
    "script-src 'self'; "
    "style-src 'self' 'unsafe-inline'; "
    "img-src 'self' data:; "
    "font-src 'self'; "
    "connect-src 'self'; "
    "object-src 'none'; "
    "frame-ancestors 'none'; "
    "base-uri 'none'; "
    "form-action 'self'"
)


def headers(https: bool = False) -> dict[str, str]:
    out = {
        "X-Content-Type-Options": "nosniff",
        "Referrer-Policy": "strict-origin-when-cross-origin",
        "X-Frame-Options": "DENY",
        "Content-Security-Policy": CSP,
        "Permissions-Policy": "geolocation=(), camera=(), microphone=(), payment=()",
        "Cross-Origin-Opener-Policy": "same-origin",
    }
    if https:
        # Only over HTTPS: sending HSTS on plain HTTP is ignored by browsers and hides the mistake.
        out["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    return out
