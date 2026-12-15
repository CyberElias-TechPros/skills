"""Build the offline bundle and icons the Android app (and the PWA) run on.

Everything the app shows is generated here from the same CSVs the router reads, so the app
cannot drift from the catalogue without `--check` failing in CI.

    python3 tools/build_app.py            # regenerate app/data + icons + parity fixtures
    python3 tools/build_app.py --check    # fail if regeneration would change anything
"""
from __future__ import annotations

import argparse
import datetime
import glob
import hashlib
import json
import os
from typing import Optional
import re
import struct
import sys
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from router.data import load  # noqa: E402
from tools import ads, legal, prerender  # noqa: E402
from router import search as search_mod  # noqa: E402
from router.search import ALIASES, STOPWORDS  # noqa: E402

APP = os.path.join(ROOT, "app")
WWW = os.path.join(APP, "www")
SHELL = ["index.html", "styles.css", "app.js", "core.js", "i18n.js", "lang.js",
         "manifest.webmanifest", "sw.js"]
MASTER = os.path.join(ROOT, "app-planning", "MASTER.md")
SITE_CONFIG = os.path.join(ROOT, "site.config.json")

LAYER_NAMES = {
    1: "Strategy and viability",
    2: "Product definition and experience",
    3: "Technical and data architecture",
    4: "Trust, risk and governance",
    5: "Delivery and market launch",
    6: "Operations and evolution",
}

FIELD_KEYS = {
    "Purpose": "purpose", "Requirement": "requirement", "Options": "options",
    "Depends on": "depends", "Risks": "risks", "Owner": "owner",
    "Evidence": "evidence", "Acceptance": "acceptance", "Lifecycle": "lifecycle",
}

PERMISSIVE = {
    "MIT", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "BSD-3-Clause-Clear", "0BSD", "ISC",
    "Unlicense", "CC0-1.0", "Zlib", "Python-2.0", "PSF-2.0", "PostgreSQL", "Artistic-2.0", "WTFPL",
}
WEAK = {"MPL-2.0", "LGPL-2.1", "LGPL-3.0", "EPL-2.0", "CDDL-1.0", "CDDL-1.1", "MS-PL"}
STRONG = {"GPL-2.0", "GPL-3.0", "AGPL-3.0", "OSL-3.0", "GPL-3.0-or-later", "AGPL-3.0-or-later"}
DOCS = {"CC-BY-4.0", "CC-BY-SA-4.0", "CC-BY-3.0"}


def licence_class(licence: str) -> str:
    if licence in ("none", "None detected", "", "—"):
        return "absent"
    if licence in PERMISSIVE:
        return "permissive"
    if licence in DOCS:
        return "docs"
    if licence in WEAK:
        return "weak"
    if licence in STRONG:
        return "strong"
    if licence == "NOASSERTION":
        return "unclear"
    return "other"


def _read_bytes(path: str) -> Optional[bytes]:
    with open(path, "rb") as handle:
        return handle.read()


def _read_text(path: str) -> str:
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def parse_areas() -> list[dict]:
    text = _read_text(MASTER)
    areas = []
    blocks = re.split(r"\n### ", text)
    for block in blocks[1:]:
        head, _, body = block.partition("\n")
        match = re.match(r"([A-Z]\d+) · (.+?) · `([UC])`", head.strip())
        if not match:
            continue
        area_id, title, kind = match.groups()
        trigger = re.search(r"\(trigger: (.+?)\)", head)
        fields = {}
        for line in body.splitlines():
            bullet = re.match(r"- \*\*(.+?)\*\* — (.*)$", line)
            if bullet and bullet.group(1) in FIELD_KEYS:
                fields[FIELD_KEYS[bullet.group(1)]] = bullet.group(2).strip()
        areas.append({
            "id": area_id, "title": title, "type": kind,
            "trigger": trigger.group(1) if trigger else "",
            **{key: fields.get(key, "") for key in FIELD_KEYS.values()},
        })
    return areas


def build_catalogue() -> dict:
    cat = load()
    unique = {row.slug: row for row in cat.rows}

    rows = []
    for row in cat.rows:
        rows.append({
            "n": row.name, "u": row.url, "s": row.slug, "d": row.domain, "p": row.pack,
            "t": row.resource_type, "l": row.licence, "lc": licence_class(row.licence),
            "m": row.maintenance, "q": row.quality, "sk": row.skill_files,
            "v": row.last_verified, "r": row.role_ids,
            "desc": cat.verification.get(row.slug, {}).get("description", ""),
        })

    packs = []
    for code in cat.packs():
        members = cat.pack(code)
        packs.append({
            "code": code, "domain": members[0].domain if members else code,
            "count": len(members),
            "permissive": sum(1 for r in members if r.permissive),
            "archived": sum(1 for r in members if r.maintenance == "archived"),
            "roles": cat.roles_for_domain(code),
        })

    roles = [{
        "id": r["role_id"], "role": r["role"], "family": r["family"],
        "pp": r["primary_pack"].replace("-20", ""), "pd": r["primary_domain"],
        "sp": r["secondary_pack"].replace("-20", ""), "sd": r["secondary_domain"],
    } for r in cat.roles]

    areas = parse_areas()
    owner = {}
    with open(os.path.join(ROOT, "app-planning", "roles", "ownership.csv"), newline="",
              encoding="utf-8") as handle:
        import csv
        for record in csv.DictReader(handle):
            owner[record["area"]] = record
    for area in areas:
        record = owner.get(area["id"], {})
        area["role"] = record.get("role_id", "")
        area["roleLabel"] = record.get("accountable_role", "")
        area["layer"] = int(record["layer"].split(" ", 1)[0]) if record.get("layer") else 1
        area["consulted"] = (record.get("consulted_ids") or "").split()
        area["consultedLabels"] = [x.strip() for x in (record.get("consulted_roles") or "").split(",") if x.strip()]

    layers = [{"n": n, "name": name} for n, name in sorted(LAYER_NAMES.items())]
    return {
        "generated": cat.verified_on(),
        "counts": {"slots": len(cat.rows), "unique": len(unique), "roles": len(cat.roles),
                   "assignments": len(cat.matrix), "areas": len(areas), "packs": len(packs)},
        "packs": packs, "rows": rows, "roles": roles, "areas": areas, "layers": layers,
    }


# --------------------------------------------------------------------------- icons

def _px(buf: bytearray, w: int, x: int, y: int, colour: tuple[int, int, int, int]) -> None:
    if 0 <= x < w and 0 <= y < len(buf) // (4 * w):
        i = (y * w + x) * 4
        buf[i:i + 4] = bytes(colour)


def _rect(buf, w, x0, y0, x1, y1, colour, radius=0) -> None:
    r = radius
    x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
    if not r:
        row_bytes = bytes(colour) * max(0, x1 - x0)
        for y in range(y0, y1):
            start = (y * w + x0) * 4
            buf[start:start + len(row_bytes)] = row_bytes
        return
    for y in range(int(y0), int(y1)):
        for x in range(int(x0), int(x1)):
            if r:
                cx = min(max(x, x0 + r), x1 - r - 1)
                cy = min(max(y, y0 + r), y1 - r - 1)
                if (x - cx) ** 2 + (y - cy) ** 2 > r * r:
                    continue
            _px(buf, w, x, y, colour)


def _png(width: int, height: int, buf: bytearray) -> bytes:
    raw = b"".join(b"\x00" + bytes(buf[y * width * 4:(y + 1) * width * 4]) for y in range(height))

    def chunk(tag: bytes, data: bytes) -> bytes:
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    header = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


BG = (14, 17, 22, 255)
AMBER = (240, 180, 41, 255)
TEAL = (61, 220, 151, 255)
GREY = (139, 152, 165, 255)
CLEAR = (0, 0, 0, 0)


def glyph(buf, size: int, inset_frac: float) -> None:
    """The mark: three ranked bars, wide to narrow."""
    inset = size * inset_frac
    usable = size - 2 * inset
    bar_h = usable * 0.17
    gap = usable * 0.105
    top = inset + usable * 0.16
    for i, (w_frac, colour) in enumerate(zip((1.0, 0.74, 0.50), (AMBER, TEAL, GREY))):
        y = top + i * (bar_h + gap)
        _rect(buf, size, inset, y, inset + usable * w_frac, y + bar_h, colour, radius=int(bar_h / 2))


def clip_circle(buf, size: int) -> None:
    centre = (size - 1) / 2
    radius = size / 2
    for y in range(size):
        for x in range(size):
            if (x - centre) ** 2 + (y - centre) ** 2 > radius * radius:
                i = (y * size + x) * 4
                buf[i:i + 4] = bytes(CLEAR)


def icon(size: int, maskable: bool = False, *, round_icon: bool = False,
         foreground: bool = False) -> bytes:
    buf = bytearray(size * size * 4)
    if foreground:
        glyph(buf, size, 0.26)
        return _png(size, size, buf)
    if maskable:
        _rect(buf, size, 0, 0, size, size, BG)
        glyph(buf, size, 0.20)
        return _png(size, size, buf)
    if round_icon:
        _rect(buf, size, 0, 0, size, size, BG)
        clip_circle(buf, size)
        glyph(buf, size, 0.20)
        inner = bytearray(size * size * 4)
        _rect(inner, size, 0, 0, size, size, BG)
        glyph(inner, size, 0.20)
        clip_circle(inner, size)
        return _png(size, size, inner)
    _rect(buf, size, 0, 0, size, size, BG, radius=int(size * 0.22))
    glyph(buf, size, 0.14)
    return _png(size, size, buf)


def splash(size: int) -> bytes:
    buf = bytearray(size * size * 4)
    _rect(buf, size, 0, 0, size, size, BG)
    inset = size * 0.37
    usable = size - 2 * inset
    bar_h = usable * 0.15
    gap = usable * 0.10
    top = size * 0.5 - (3 * bar_h + 2 * gap) / 2
    for i, (w_frac, colour) in enumerate(zip((1.0, 0.74, 0.50), (AMBER, TEAL, GREY))):
        y = top + i * (bar_h + gap)
        _rect(buf, size, inset, y, inset + usable * w_frac, y + bar_h, colour, radius=int(bar_h / 2))
    return _png(size, size, buf)


ICON_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" role="img" aria-label="AI Skills">
  <rect width="512" height="512" rx="112" fill="#0e1116"/>
  <rect x="72" y="150" width="368" height="62" rx="31" fill="#f0b429"/>
  <rect x="72" y="240" width="272" height="62" rx="31" fill="#3ddc97"/>
  <rect x="72" y="330" width="184" height="62" rx="31" fill="#8b98a5"/>
</svg>
"""


# --------------------------------------------------------------------------- fixtures

PARITY_QUERIES = [
    "load testing a checkout flow",
    "gdpr consent for a marketing site",
    "how do I make a react form accessible",
    "kubernetes rollout strategy",
    "dependency scanning",
    "wcag evidence for procurement",
    "incident runbook",
    "mutation testing",
    "design tokens",
    "data lineage",
    "zzzq quuxblat frobnicate",
]


def build_lang() -> bytes:
    """The search vocabulary, exported from the Python source so the port cannot drift."""
    lines = ["// Generated by tools/build_app.py from router/search.py — do not edit.",
             "export const ALIASES = " + json.dumps(ALIASES, ensure_ascii=False, indent=0, sort_keys=True) + ";",
             "export const STOPWORDS = new Set(" + json.dumps(sorted(STOPWORDS), ensure_ascii=False) + ");",
             ""]
    return "\n".join(lines).encode("utf-8")


def build_fixtures(cat) -> dict:
    cases = []
    for query in PARITY_QUERIES:
        hits = search_mod.search(cat, query, limit=5)
        cases.append({"query": query, "limit": 5, "expect": [h.row.slug for h in hits]})
    for query in ("security", "accessibility", "test"):
        hits = search_mod.search(cat, query, limit=3, licence="permissive")
        cases.append({"query": query, "limit": 3, "licence": "permissive",
                      "expect": [h.row.slug for h in hits]})
    return {"note": "Generated by tools/build_app.py from router/search.py — the JS port must match.",
            "cases": cases}


# --------------------------------------------------------------------------- android

RES = os.path.join(APP, "android", "app", "src", "main", "res")
DENSITIES = {"mdpi": 48, "hdpi": 72, "xhdpi": 96, "xxhdpi": 144, "xxxhdpi": 192}
FOREGROUND = {"mdpi": 108, "hdpi": 162, "xhdpi": 216, "xxhdpi": 324, "xxxhdpi": 432}

COLORS_XML = """<?xml version="1.0" encoding="utf-8"?>
<resources>
    <color name="colorPrimary">#0E1116</color>
    <color name="colorPrimaryDark">#0E1116</color>
    <color name="colorAccent">#F0B429</color>
</resources>
"""

BACKGROUND_XML = """<?xml version="1.0" encoding="utf-8"?>
<resources>
    <color name="ic_launcher_background">#0E1116</color>
</resources>
"""


def android_outputs(files: dict[str, bytes]) -> None:
    """Brand the native shell. Skipped when the Android project has not been added yet."""
    if not os.path.isdir(RES):
        return
    for density, size in DENSITIES.items():
        files[os.path.join(RES, f"mipmap-{density}", "ic_launcher.png")] = icon(size)
        files[os.path.join(RES, f"mipmap-{density}", "ic_launcher_round.png")] = icon(size, round_icon=True)
    for density, size in FOREGROUND.items():
        files[os.path.join(RES, f"mipmap-{density}", "ic_launcher_foreground.png")] = icon(size, foreground=True)
    files[os.path.join(RES, "drawable", "splash.png")] = splash(1440)
    files[os.path.join(RES, "values", "colors.xml")] = COLORS_XML.encode("utf-8")
    files[os.path.join(RES, "values", "ic_launcher_background.xml")] = BACKGROUND_XML.encode("utf-8")


# --------------------------------------------------------------------------- write

# Files the HTML asks for: they get a content-derived stamp in the URL so a CDN can cache them
# for a year. `sw.js` and `index.html` are deliberately not here — they are the two things that
# must be revalidated on every visit for a deploy to reach anyone.
STAMPED_HTML = ["styles.css", "app.js", "manifest.webmanifest"]
# The modules are not linked from the HTML: they are imported by each other, so their specifiers
# get the same stamp inside the built copies of app.js and core.js.
STAMPED_MODULES = ["core.js", "i18n.js", "lang.js"]
STAMPED = STAMPED_HTML + STAMPED_MODULES

# vercel.json is the single source of truth for response headers; Cloudflare Pages and Netlify
# read the same rules from a generated `_headers` file instead, so the two hosts cannot drift.
# Cloudflare writes wildcards as `*`, Vercel as `(.*)`; everything else is a literal path.
def header_pattern(source: str) -> str:
    return source.replace("(.*)", "*")


def site_base() -> str:
    """The public origin, if it has been set: `site.config.json` → `baseUrl`.

    Empty by default, because guessing a domain would put someone else's URL in a canonical tag.
    With it set, the build also emits `sitemap.xml` — sitemap locations must be absolute.
    """
    try:
        with open(SITE_CONFIG, encoding="utf-8") as handle:
            configured = str(json.load(handle).get("baseUrl", "")).strip()
    except (FileNotFoundError, json.JSONDecodeError, AttributeError):
        configured = ""
    if configured:
        return configured.rstrip("/")
    # On Vercel the production origin is known at build time. Using it is better than shipping
    # relative canonicals and no sitemap; an explicit `baseUrl` always wins, and a preview
    # deployment (which has no stable production URL) still falls back to relative URLs.
    host = os.environ.get("VERCEL_PROJECT_PRODUCTION_URL", "").strip().strip("/")
    return f"https://{host}" if host else ""


def headers_file() -> bytes:
    """Render `_headers` from vercel.json — one rule set, two hosts."""
    with open(os.path.join(ROOT, "vercel.json"), encoding="utf-8") as handle:
        config = json.load(handle)
    lines: list[str] = []
    # The catch-all goes first: Cloudflare applies every matching rule in order, so a specific
    # path that comes later overrides anything the catch-all said about the same header.
    rules = config.get("headers", [])
    for rule in sorted(rules, key=lambda r: 0 if r["source"] == "/(.*)" else 1):
        lines.append(header_pattern(rule["source"]))
        for header in rule["headers"]:
            lines.append(f"  {header['key']}: {header['value']}")
        lines.append("")
    return ("\n".join(lines).rstrip("\n") + "\n").encode("utf-8")


def stamped_shell(files: dict[str, bytes], build_id: str) -> dict[str, bytes]:
    """Point the HTML and the precache list at `?v=<build id>` URLs, so `immutable` is honest."""
    html = files[os.path.join(WWW, "index.html")].decode("utf-8")
    for name in STAMPED_HTML:
        html = html.replace(f'"./{name}"', f'"./{name}?v={build_id}"')
    files[os.path.join(WWW, "index.html")] = html.encode("utf-8")

    for importer in ("app.js", "core.js"):
        path = os.path.join(WWW, importer)
        source = files[path].decode("utf-8")
        for name in STAMPED_MODULES:
            source = source.replace(f"'./{name}'", f"'./{name}?v={build_id}'")
        files[path] = source.encode("utf-8")

    sw = files[os.path.join(WWW, "sw.js")].decode("utf-8")
    for name in STAMPED:
        sw = sw.replace(f"'./{name}'", f"'./{name}?v={build_id}'")
    sw = sw.replace("const SHELL = 'sd-shell-v2';",
                    f"const SHELL = 'sd-shell-v2';   // build {build_id}")
    files[os.path.join(WWW, "sw.js")] = sw.encode("utf-8")
    return files


def outputs() -> dict[str, bytes]:
    cat = load()
    data = build_catalogue()
    files = {
        os.path.join(APP, "data", "catalogue.json"):
            (json.dumps(data, ensure_ascii=False, separators=(",", ":")) + "\n").encode("utf-8"),
        os.path.join(APP, "tests", "parity.fixtures.json"):
            (json.dumps(build_fixtures(cat), ensure_ascii=False, indent=1) + "\n").encode("utf-8"),
        os.path.join(APP, "icons", "icon-192.png"): icon(192),
        os.path.join(APP, "icons", "icon-512.png"): icon(512),
        os.path.join(APP, "icons", "maskable-512.png"): icon(512, maskable=True),
        os.path.join(APP, "icons", "icon.svg"): ICON_SVG.encode("utf-8"),
        os.path.join(APP, "lang.js"): build_lang(),
    }
    stamp = hashlib.sha256(files[os.path.join(APP, "data", "catalogue.json")]).hexdigest()[:12]
    files[os.path.join(APP, "data", "version.txt")] = (stamp + "\n").encode("utf-8")

    # app/www is what Capacitor copies into the Android APK. Generated, never edited.
    ads_settings = ads.current(SITE_CONFIG)
    for name in SHELL + (["ads.js"] if ads_settings["client"] else []):
        source = os.path.join(APP, name)
        if os.path.isfile(source):
            files[os.path.join(WWW, name)] = _read_bytes(source)
    for name in ("icon.svg", "icon-192.png", "icon-512.png", "maskable-512.png"):
        files[os.path.join(WWW, "icons", name)] = files[os.path.join(APP, "icons", name)]
    for name in ("catalogue.json", "version.txt"):
        files[os.path.join(WWW, "data", name)] = files[os.path.join(APP, "data", name)]

    # One id for the whole bundle: changes when any of these files change, which is when a
    # year-long cache entry has to become a different URL.
    fingerprint = hashlib.sha256()
    for name in STAMPED + ["index.html", "sw.js"]:
        fingerprint.update(name.encode("utf-8"))
        fingerprint.update(files[os.path.join(WWW, name)])
    fingerprint.update(files[os.path.join(WWW, "data", "catalogue.json")])
    build_id = fingerprint.hexdigest()[:10]

    stamped_shell(files, build_id)

    # One document per view: a hash is not a URL a crawler or a chat app can use.
    base = site_base()
    shell = prerender.configure_shell(
        prerender.site_origin(files[os.path.join(WWW, "index.html")].decode("utf-8"), base),
        prerender.planner_url(), ads_settings["client"], ads_settings["slot"])
    files[os.path.join(WWW, "index.html")] = shell.encode("utf-8")
    for rel, content in prerender.pages(data, shell, base).items():
        files[os.path.join(WWW, *rel.split("/"))] = content
    # The pages a launch is judged on: generated from docs/legal/, so the published text and the
    # source cannot disagree.
    for rel, content in legal.pages(shell, base).items():
        files[os.path.join(WWW, *rel.split("/"))] = content
    files[os.path.join(WWW, "404.html")] = prerender.not_found(shell, base)
    files[os.path.join(WWW, "robots.txt")] = prerender.robots(base)
    if ads.ads_txt(ads_settings["client"]):
        files[os.path.join(WWW, "ads.txt")] = ads.ads_txt(ads_settings["client"]).encode("utf-8")
    # What answer engines read: the catalogue stated plainly, and the whole thing in plain text.
    files[os.path.join(WWW, "llms.txt")] = prerender.llms(data, base)
    files[os.path.join(WWW, "llms-full.txt")] = prerender.llms_full(data, base)
    atom = prerender.feed(data, base)
    if atom is not None:
        files[os.path.join(WWW, "feed.xml")] = atom
    sitemap = prerender.sitemap(data, base, legal.PATHS)
    if sitemap is not None:
        files[os.path.join(WWW, "sitemap.xml")] = sitemap
    security = legal.security_txt(base)
    if security is not None:
        files[os.path.join(WWW, ".well-known", "security.txt")] = security

    files[os.path.join(WWW, "_headers")] = headers_file()
    android_outputs(files)
    return files


def freshness_warning(days: int = 45) -> Optional[str]:
    """The catalogue's claim is dated. Say so when the date is old enough to mislead."""
    try:
        with open(os.path.join(APP, "data", "catalogue.json"), encoding="utf-8") as handle:
            generated = json.load(handle).get("generated") or ""
        stamp = datetime.date.fromisoformat(generated)
    except (OSError, ValueError, TypeError):
        return None
    age = (datetime.date.today() - stamp).days
    if age <= days:
        return None
    return (f"catalogue verified {generated} is {age} days old; the 45-day freshness rule needs "
            f"'python3 directory/verify.py' and a rebuild before this is published")


def main(check: bool = False) -> int:
    files = outputs()
    changed = []
    warning = freshness_warning()
    if warning:
        print("warning: " + warning, file=sys.stderr)
    # Views that no longer exist must not linger in the bundle as browsable pages.
    if os.path.isdir(WWW):
        for root, _dirs, names in os.walk(WWW):
            for name in names:
                path = os.path.join(root, name)
                if path not in files:
                    if not check:
                        os.remove(path)
                    changed.append(path)
        if not check:
            for root, dirs, _names in os.walk(WWW, topdown=False):
                for name in dirs:
                    path = os.path.join(root, name)
                    if os.path.isdir(path) and not os.listdir(path):
                        os.rmdir(path)
    for path, content in files.items():
        if check and path.startswith(WWW + os.sep):
            continue  # app/www is a build directory: regenerated by the Android workflow, not tracked
        os.makedirs(os.path.dirname(path), exist_ok=True)
        current = _read_bytes(path) if os.path.isfile(path) else None
        if current != content:
            changed.append(os.path.relpath(path, ROOT))
            if not check:
                with open(path, "wb") as handle:
                    handle.write(content)
    if check:
        if changed:
            print("app bundle is out of date: " + ", ".join(changed), file=sys.stderr)
            return 1
        print(f"app bundle is current ({len(files)} files)")
        return 0
    # The per-density splash images Capacitor ships are replaced by one scalable splash.
    removed = 0
    if not check:
        for folder in glob.glob(os.path.join(RES, "drawable-land-*")) + glob.glob(os.path.join(RES, "drawable-port-*")):
            for path in glob.glob(os.path.join(folder, "splash.png")):
                os.remove(path)
                removed += 1
    print(f"wrote {len(changed)} changed of {len(files)} file(s)"
          + (f", removed {removed} superseded splash image(s)" if removed else ""))
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    raise SystemExit(main(check=parser.parse_args().check))
