"""AdSense, off by default and never in the way.

Advertising is a switch, not a feature. With no publisher ID configured the build contains no ad
markup, no ad script, no `ads.txt` and no third-party origin in its Content-Security-Policy — the
offline, no-tracking guarantees stay true. With one configured, exactly the pages with real content
get one labelled unit, behind an opt-in consent gate, and the policy widens only by the domains the
ad network needs.

    python3 tools/ads.py --status
    python3 tools/ads.py --enable ca-pub-1234567890123456 1234567890
    python3 tools/ads.py --disable

`--enable` changes three things, all reversible: `site.config.json` (client and slot), the
`Content-Security-Policy` in `vercel.json` (the header and the generated `_headers` both come from
it), and nothing else. Run `python3 tools/build_app.py` afterwards.

Placement policy is deliberate and enforced in `ads.js` and by the tests:

- **Only content pages**: `/repo/…`, `/area/…`, `/role/…`, `/pack/…`.
- **Never** on search results, saved rows, compare, audit, the FAQ, legal pages, the 404, or the
  planner product. Those are either thin, personal, or behind a login — all bad for a reader and for
  a review.
- **Never** in the Android app: mobile ads are AdMob's programme, not AdSense's, and this app does
  not carry them.
"""
from __future__ import annotations

import json
import os
import re
from typing import Optional

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STRICT_CSP = ("default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; "
              "script-src 'self'; connect-src 'self'; base-uri 'none'; form-action 'none'; "
              "frame-ancestors 'none'")

# What the ad network needs and nothing else: the loader, the auction, the creative, the measurement
# pixels. Kept in one place so the policy and the documentation cannot drift.
AD_ORIGINS = {
    "script": ["https://pagead2.googlesyndication.com", "https://*.googlesyndication.com",
               "https://*.doubleclick.net", "https://*.google.com", "https://*.gstatic.com",
               "https://*.googleadservices.com", "https://*.adtrafficquality.google"],
    "img": ["https://*.google.com", "https://*.gstatic.com", "https://*.googleusercontent.com",
            "https://*.doubleclick.net", "https://*.googlesyndication.com",
            "https://*.adtrafficquality.google"],
    "connect": ["https://*.google.com", "https://*.googlesyndication.com",
                "https://*.doubleclick.net", "https://*.googleadservices.com",
                "https://*.adtrafficquality.google"],
    "frame": ["https://*.google.com", "https://*.googlesyndication.com",
              "https://*.doubleclick.net", "https://*.googleadservices.com"],
}

CONTENT_PREFIXES = ("/repo/", "/area/", "/role/", "/pack/")

MARK_START = "<!-- ads:start -->"
MARK_END = "<!-- ads:end -->"
AD_SCRIPT = '<script src="./ads.js" defer></script>'


def normalize(client: str) -> str:
    """`ca-pub-…` is what the tag uses; a bare `pub-…` is accepted and normalised."""
    client = (client or "").strip()
    if not client:
        return ""
    if re.fullmatch(r"pub-\d{6,20}", client):
        return "ca-" + client
    return client if re.fullmatch(r"ca-pub-\d{6,20}", client) else ""


def eligible(path: str) -> bool:
    return str(path or "").startswith(CONTENT_PREFIXES)


def ads_txt(client: str) -> Optional[str]:
    client = normalize(client)
    if not client:
        return None
    publisher = client.removeprefix("ca-")
    return f"google.com, {publisher}, DIRECT, f08c47fec0942fa0\n"


def csp(client: str) -> str:
    """The strict policy, or the same policy plus exactly the ad network's origins."""
    if not normalize(client):
        return STRICT_CSP
    parts = [
        "default-src 'self'",
        "img-src 'self' data: " + " ".join(AD_ORIGINS["img"]),
        "style-src 'self' 'unsafe-inline'",
        "script-src 'self' " + " ".join(AD_ORIGINS["script"]),
        "connect-src 'self' " + " ".join(AD_ORIGINS["connect"]),
        "frame-src " + " ".join(AD_ORIGINS["frame"]),
        "base-uri 'none'",
        "form-action 'none'",
        "frame-ancestors 'none'",
    ]
    return "; ".join(parts)


def block(client: str, slot: str) -> str:
    """One labelled unit, hidden until consent and eligibility are settled in `ads.js`."""
    client = normalize(client)
    if not client or not str(slot or "").strip():
        return ""
    slot = re.sub(r"\D", "", str(slot))
    return (
        f'{MARK_START}\n'
        '<aside class="ad-slot" id="ad-slot" aria-label="Advertisement" hidden>\n'
        '  <span class="ad-label">Advertisement</span>\n'
        f'  <ins class="adsbygoogle" data-ad-client="{client}" data-ad-slot="{slot}"\n'
        '       data-ad-format="auto" data-full-width-responsive="true"></ins>\n'
        '</aside>\n'
        f"{AD_SCRIPT}\n"
        f'{MARK_END}'
    )


def strip_block(shell: str) -> str:
    return re.sub(re.escape(MARK_START) + r".*?" + re.escape(MARK_END), "", shell, flags=re.S)


def apply_to_shell(shell: str, client: str, slot: str) -> str:
    """Remove any ad block, then add the configured one. Idempotent, which `--check` relies on."""
    shell = strip_block(shell)
    markup = block(client, slot)
    if markup:
        shell = shell.replace("<footer class=\"site-footer\">", markup + "\n\n<footer class=\"site-footer\">", 1)
    return shell


def apply_csp(template: str, client: str) -> str:
    """Rewrite the CSP header value in `vercel.json`, or return it unchanged when there is none."""
    pattern = r'("key"\s*:\s*"Content-Security-Policy"\s*,\s*"value"\s*:\s*")[^"]*(")'
    return re.sub(pattern, lambda match: match.group(1) + csp(client) + match.group(2), template)


def enable(client: str, slot: str, config_path: str, vercel_path: str) -> dict:
    client = normalize(client)
    slot = re.sub(r"\D", "", str(slot or ""))
    if not client or not slot:
        raise SystemExit("usage: tools/ads.py --enable ca-pub-<publisher id> <ad slot id>")
    with open(config_path, encoding="utf-8") as handle:
        config = json.load(handle)
    config["ads"] = {"client": client, "slot": slot}
    with open(config_path, "w", encoding="utf-8") as handle:
        json.dump(config, handle, indent=2)
        handle.write("\n")
    with open(vercel_path, encoding="utf-8") as handle:
        vercel = handle.read()
    updated = apply_csp(vercel, client)
    with open(vercel_path, "w", encoding="utf-8") as handle:
        handle.write(updated)
    return {"client": client, "slot": slot, "csp_rewritten": updated != vercel}


def disable(config_path: str, vercel_path: str) -> dict:
    with open(config_path, encoding="utf-8") as handle:
        config = json.load(handle)
    config["ads"] = {"client": "", "slot": ""}
    with open(config_path, "w", encoding="utf-8") as handle:
        json.dump(config, handle, indent=2)
        handle.write("\n")
    with open(vercel_path, encoding="utf-8") as handle:
        vercel = handle.read()
    updated = apply_csp(vercel, "")
    with open(vercel_path, "w", encoding="utf-8") as handle:
        handle.write(updated)
    return {"client": "", "slot": "", "csp_rewritten": updated != vercel}


def current(config_path: Optional[str] = None) -> dict:
    path = config_path or os.path.join(ROOT, "site.config.json")
    try:
        with open(path, encoding="utf-8") as handle:
            ads = json.load(handle).get("ads") or {}
    except (OSError, ValueError):
        ads = {}
    return {"client": normalize(ads.get("client", "")), "slot": str(ads.get("slot", "") or "")}


def main(argv: Optional[list[str]] = None) -> int:
    import argparse

    parser = argparse.ArgumentParser(description="Turn AdSense on or off for this deployment.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--enable", nargs=2, metavar=("CLIENT", "SLOT"))
    group.add_argument("--disable", action="store_true")
    group.add_argument("--status", action="store_true")
    args = parser.parse_args(argv)

    config_path = os.path.join(ROOT, "site.config.json")
    vercel_path = os.path.join(ROOT, "vercel.json")

    if args.status:
        ads = current(config_path)
        print(f"ads: {'on' if ads['client'] else 'off'}"
              + (f" · {ads['client']} · slot {ads['slot']}" if ads["client"] else ""))
        return 0
    if args.disable:
        result = disable(config_path, vercel_path)
        print("ads: off · CSP restored" if result["csp_rewritten"] else "ads: off")
        print("now run: python3 tools/build_app.py")
        return 0
    result = enable(args.enable[0], args.enable[1], config_path, vercel_path)
    print(f"ads: on · {result['client']} · slot {result['slot']}"
          + (" · CSP rewritten" if result["csp_rewritten"] else " · CSP already allowed the ad origins"))
    print("now run: python3 tools/build_app.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
