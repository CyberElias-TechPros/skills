"""One real HTML page per view, so the catalogue exists for crawlers and for sharing.

The app renders in the browser and always will; that is what makes it work offline. But a hash route
is not a URL: `example.com/#/repo/gatling/gatling` is `example.com/` to a search engine and to every
chat app that tries to preview a link. So the build writes a document for each view — the row's facts,
its links, its structured data — and the app takes over the moment its script runs.

Generated, never edited: `python3 tools/build_app.py` writes these into `app/www` and `--check` fails
if they are stale. Every page is stamped with the same build id as the assets it loads.
"""
from __future__ import annotations

import html
import json
import re
from typing import Iterable, Optional

SITE_NAME = "Skills Directory"
VIEWS = ["packs", "roles", "plan", "more", "audit", "compare", "saved", "about", "search"]
# Personal views: they hold whatever the reader typed or ticked, so they exist (a deep link must not
# 404) but they are not worth indexing.
NOINDEX = {"audit", "compare", "saved", "more", "search"}


def esc(value) -> str:
    return html.escape(str(value if value is not None else ""), quote=True)


def _json(payload: dict) -> str:
    """JSON for a <script type="application/ld+json"> block, safe inside HTML."""
    return json.dumps(payload, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def clip(text: str, limit: int) -> str:
    text = " ".join(str(text or "").split())
    if len(text) <= limit:
        return text
    cut = text[:limit - 1].rsplit(" ", 1)[0]
    return (cut or text[:limit - 1]).rstrip(",.;:—- ") + "…"


def slug_path(prefix: str, slug: str) -> str:
    return "/" + prefix + "/" + "/".join(_quote(part) for part in str(slug).split("/")) + "/"


def _quote(part: str) -> str:
    from urllib.parse import quote
    return quote(part, safe="")


# --------------------------------------------------------------------------- shell surgery

_TITLE = re.compile(r"<title>.*?</title>", re.S)
_DESCRIPTION = re.compile(r'<meta name="description" content="[^"]*">')
_OG_TITLE = re.compile(r'<meta property="og:title" content="[^"]*">')
_OG_DESCRIPTION = re.compile(r'<meta property="og:description" content="[^"]*">')
_OG_TYPE = re.compile(r'<meta property="og:type" content="[^"]*">')
_NOSCRIPT = re.compile(r"<noscript>.*?</noscript>", re.S)


def render_page(shell: str, *, path: str, title: str, description: str, body: str,
                jsonld: Optional[Iterable[dict]] = None, base: str = "",
                noindex: bool = False, og_type: str = "article") -> str:
    """Take the app's shell and return a document that says what this view is."""
    out = shell
    out = _NOSCRIPT.sub("", out)
    out = _TITLE.sub(f"<title>{esc(title)}</title>", out, count=1)
    out = _DESCRIPTION.sub(f'<meta name="description" content="{esc(description)}">', out, count=1)
    out = _OG_TITLE.sub(f'<meta property="og:title" content="{esc(title)}">', out, count=1)
    out = _OG_DESCRIPTION.sub(f'<meta property="og:description" content="{esc(description)}">', out, count=1)
    out = _OG_TYPE.sub(f'<meta property="og:type" content="{esc(og_type)}">', out, count=1)

    canonical = f"{base}{path}" if base else path
    head = [f'<link rel="canonical" href="{esc(canonical)}">',
            f'<meta property="og:site_name" content="{esc(SITE_NAME)}">',
            '<meta name="twitter:card" content="summary">',
            f'<meta name="twitter:title" content="{esc(title)}">',
            f'<meta name="twitter:description" content="{esc(description)}">']
    if base:
        head.append(f'<meta property="og:url" content="{esc(canonical)}">')
        head.append(f'<meta property="og:image" content="{esc(base)}/icons/icon-512.png">')
    if noindex:
        head.append('<meta name="robots" content="noindex,follow">')
    for block in (jsonld or []):
        head.append(f'<script type="application/ld+json">{_json(block)}</script>')
    out = out.replace("</head>", "  " + "\n  ".join(head) + "\n</head>", 1)

    # The view container keeps its id: the app replaces its contents when the script runs, and a
    # reader with no JavaScript still gets the row, the links and the date.
    start = out.index('<main id="main"')
    end = out.index("</main>", start)
    main = out[start:end]
    view_start = main.index('<div id="view">') + len('<div id="view">')
    main = main[:view_start] + "\n" + body + "\n  </div>\n"
    out = out[:start] + main + out[end:]

    # Root every asset reference: a page at /repo/x/y/ cannot resolve "./styles.css", and the
    # home page might as well be consistent with the rest.
    out = out.replace('href="./', 'href="/').replace('src="./', 'src="/')
    return out


# --------------------------------------------------------------------------- content

def _breadcrumbs(base: str, crumbs: list[tuple[str, str]]) -> dict:
    items = [{
        "@type": "ListItem", "position": index + 1, "name": name,
        "item": f"{base}{href}" if base else href,
    } for index, (name, href) in enumerate(crumbs)]
    return {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": items}


def _row_facts(row: dict) -> str:
    facts = [
        ("Licence", f"{esc(row['l'])} ({esc(row['lc'])})"),
        ("State", esc(row["m"])),
        ("Quality", f"Q{esc(row['q'])}"),
        ("Verified", esc(row["v"])),
        ("Domain", f"{esc(row['d'])} ({esc(row['p'])}-20)"),
    ]
    if row.get("t"):
        facts.append(("Type", esc(row["t"])))
    rows = "".join(f"<dt>{name}</dt><dd>{value}</dd>" for name, value in facts)
    return f'<dl class="kv">{rows}</dl>'


def _row_list(rows: list[dict], *, numbered: bool = True) -> str:
    items = []
    for index, row in enumerate(rows, start=1):
        rank = f'<span class="rank">{index}</span>' if numbered else ""
        items.append(
            f'<li><a href="{slug_path("repo", row["s"])}">{rank}{esc(row["n"])}</a> '
            f'<span class="fine">{esc(row["s"])} · {esc(row["l"])} · {esc(row["m"])} · verified {esc(row["v"])}</span></li>'
        )
    return f'<ol class="seo-list">{"".join(items)}</ol>'


def _nav() -> str:
    return ('<p class="fine"><a href="/">Catalogue</a> · <a href="/packs/">Packs</a> · '
            '<a href="/roles/">Roles</a> · <a href="/plan/">Plan</a> · <a href="/about/">About</a> · '
            '<a href="/privacy/">Privacy</a> · <a href="/terms/">Terms</a> · '
            '<a href="/accessibility/">Accessibility</a> · <a href="/licences/">Licences</a></p>')


def pages(catalogue: dict, shell: str, base: str = "") -> dict[str, bytes]:
    """Every page, keyed by its path inside the bundle."""
    out: dict[str, bytes] = {}
    generated = catalogue["generated"]
    counts = catalogue["counts"]
    rows: list[dict] = []
    seen = set()
    for row in catalogue["rows"]:
        if row["s"] in seen:
            continue
        seen.add(row["s"])
        rows.append(row)
    areas = {area["id"]: area for area in catalogue["areas"]}
    roles = {role["id"]: role for role in catalogue["roles"]}

    # ---------------------------------------------------------------- home
    pack_links = "".join(
        f'<li><a href="{slug_path("pack", pack["code"])}">{esc(pack["domain"])}</a> '
        f'<span class="fine">{esc(pack["code"])}-20 · {pack["count"]} repositories · '
        f'{pack["permissive"]} permissive</span></li>'
        for pack in catalogue["packs"]
    )
    home_body = f'''<section class="hero">
      <h2 class="display">Find the <em>repository</em><br>to open</h2>
      <p class="lede">{counts["unique"]} dated, licence-checked repositories, {counts["roles"]} roles,
      {counts["packs"]} capability packs and a {counts["areas"]}-area planning system —
      verified {generated}, readable offline.</p>
    </section>
    <div class="card"><h3>Capability packs</h3><ol class="seo-list">{pack_links}</ol></div>
    {_nav()}'''
    out["index.html"] = render_page(
        shell, path="/",
        title=f"{SITE_NAME} — {counts['unique']} dated, licence-checked repositories",
        description=clip(f"{counts['unique']} repositories, {counts['roles']} roles and a "
                         f"{counts['areas']}-area plan, each row licence-checked and verified on {generated}. Offline.", 155),
        body=home_body,
        jsonld=[{
            "@context": "https://schema.org", "@type": "WebSite", "name": SITE_NAME,
            "description": f"A dated, licence-checked catalogue of {counts['unique']} repositories.",
            "inLanguage": "en",
            **({"url": base} if base else {}),
        }, {
            "@context": "https://schema.org", "@type": "ItemList", "name": "Capability packs",
            "numberOfItems": len(catalogue["packs"]),
            "itemListElement": [{
                "@type": "ListItem", "position": index + 1, "name": pack["domain"],
                "url": f"{base}{slug_path('pack', pack['code'])}" if base else slug_path("pack", pack["code"]),
            } for index, pack in enumerate(catalogue["packs"])],
        }],
        base=base, og_type="website",
    ).encode("utf-8")

    # ---------------------------------------------------------------- a repository
    for row in rows:
        path = slug_path("repo", row["s"])
        area_ids = [area for area in str(row.get("r", "")).split() if area in areas]
        area_links = "".join(
            f'<a class="chip small" href="{slug_path("area", area)}">{esc(area)} · {esc(areas[area]["title"])}</a>'
            for area in area_ids
        )
        body = f'''<div class="view-head"><div><h2>{esc(row["n"])}</h2>
      <p class="mono-line">{esc(row["s"])} · {esc(row["d"])} · pack {esc(row["p"])}-20</p></div></div>
    <div class="card">{_row_facts(row)}
      <p style="margin-top:12px"><a class="btn primary" href="{esc(row["u"])}" rel="noopener noreferrer">Open on GitHub</a></p>
    </div>
    {f'<div class="card"><h3>What the catalogue says it is</h3><p>{esc(row.get("desc") or "")}</p></div>' if row.get("desc") else ''}
    {f'<div class="card"><h3>Planning areas it can serve ({len(area_ids)})</h3><div class="chips wrap">{area_links}</div></div>' if area_ids else ''}
    <p class="fine">Pack: <a href="{slug_path("pack", row["p"])}">{esc(row["p"])}-20</a> ·
      <a href="/packs/">all packs</a> · <a href="/">search the catalogue</a></p>'''
        out[path.lstrip("/") + "index.html"] = render_page(
            shell, path=path,
            title=clip(f'{row["s"]} — {row["n"]} · {row["l"]} licence · verified {row["v"]}', 70),
            description=clip(f'{row["n"]} — {row["l"]} licence, {row["m"]}, quality Q{row["q"]}, '
                             f'verified {row["v"]}. {" ".join(str(row.get("desc") or "").split())}', 155),
            body=body,
            jsonld=[{
                "@context": "https://schema.org", "@type": "SoftwareSourceCode",
                "name": row["n"], "codeRepository": row["u"],
                "programmingLanguage": row.get("t") or "Software",
                "license": row["l"],
                **({"description": clip(row.get("desc") or "", 300)} if row.get("desc") else {}),
            }, _breadcrumbs(base, [("Catalogue", "/"), (f"{row['p']}-20", slug_path("pack", row["p"])), (row["s"], path)])],
            base=base,
        ).encode("utf-8")

    # ---------------------------------------------------------------- a pack
    for pack in catalogue["packs"]:
        path = slug_path("pack", pack["code"])
        pack_rows = [row for row in rows if row["p"] == pack["code"]]
        body = f'''<div class="view-head"><div><h2>{esc(pack["domain"])}</h2>
      <p>{esc(pack["code"])}-20 · {pack["count"]} repositories · {round(pack["permissive"] / pack["count"] * 100)}% permissive
      · {pack["archived"]} archived</p></div></div>
    {_row_list(pack_rows)}
    <p class="fine">Roles that use this pack: {" · ".join(f'<a href="{slug_path("role", role["id"])}">{esc(role["id"])} {esc(role["role"])}</a>' for role in catalogue["roles"] if pack["code"] in (role["pp"], role["sp"]))}</p>
    {_nav()}'''
        out[path.lstrip("/") + "index.html"] = render_page(
            shell, path=path,
            title=clip(f'{pack["domain"]} — {pack["count"]} repositories ({pack["code"]}-20)', 70),
            description=clip(f'{pack["count"]} repositories for {pack["domain"].lower()}: '
                             f'{pack["permissive"]} permissive, {pack["archived"]} archived, each licence-checked and dated {generated}.', 155),
            body=body,
            jsonld=[{
                "@context": "https://schema.org", "@type": "ItemList", "name": f'{pack["domain"]} ({pack["code"]}-20)',
                "numberOfItems": len(pack_rows),
                "itemListElement": [{
                    "@type": "ListItem", "position": index + 1, "name": row["n"],
                    "url": f"{base}{slug_path('repo', row['s'])}" if base else slug_path("repo", row["s"]),
                } for index, row in enumerate(pack_rows)],
            }, _breadcrumbs(base, [("Catalogue", "/"), ("Packs", "/packs/"), (pack["domain"], path)])],
            base=base,
        ).encode("utf-8")

    # ---------------------------------------------------------------- a role
    for role in catalogue["roles"]:
        path = slug_path("role", role["id"])
        owned = [row for row in rows if row["p"] == role["pp"]]
        adjacent = [row for row in rows if role["sp"] and row["p"] == role["sp"]][:5]
        body = f'''<div class="view-head"><div><h2>{esc(role["role"])}</h2>
      <p>{esc(role["id"])} · {esc(role["family"])} · primary pack
      <a href="{slug_path("pack", role["pp"])}">{esc(role["pd"])}</a>
      {f'· adjacent <a href="{slug_path("pack", role["sp"])}">{esc(role["sd"])}</a>' if role["sp"] else ''}</p></div></div>
    <h3>Primary pack — {esc(role["pp"])}-20</h3>
    {_row_list(owned)}
    {f'<h3>Adjacent pack — {esc(role["sp"])}-20</h3>{_row_list(adjacent, numbered=False)}' if adjacent else ''}
    {_nav()}'''
        out[path.lstrip("/") + "index.html"] = render_page(
            shell, path=path,
            title=clip(f'{role["role"]} ({role["id"]}) — {len(owned)} repositories', 70),
            description=clip(f'The {len(owned)} repositories the {role["role"].lower()} role opens first, '
                             f'plus the adjacent {role["sd"]} pack. Licence-checked, verified {generated}.', 155),
            body=body,
            jsonld=[_breadcrumbs(base, [("Catalogue", "/"), ("Roles", "/roles/"), (role["role"], path)])],
            base=base,
        ).encode("utf-8")

    # ---------------------------------------------------------------- a planning area
    for area in catalogue["areas"]:
        path = slug_path("area", area["id"])
        role = roles.get(area.get("role"))
        fields = [("Purpose", area.get("purpose")), ("Requirement", area.get("requirement")),
                  ("Acceptance", area.get("acceptance")), ("Risks", area.get("risks")),
                  ("Evidence", area.get("evidence")), ("Lifecycle", area.get("lifecycle"))]
        field_html = "".join(
            f'<div class="card"><h3>{esc(name)}</h3><p>{esc(value)}</p></div>'
            for name, value in fields if value
        )
        body = f'''<div class="view-head"><div><h2>{esc(area["id"])} · {esc(area["title"])}</h2>
      <p>Layer {area["layer"]} · {"conditional" if area["type"] == "C" else "always required"}
      {f'· accountable <a href="{slug_path("role", role["id"])}">{esc(role["role"])}</a>' if role else ""}</p></div></div>
    {field_html}
    {f'<p class="fine">Pack: <a href="{slug_path("pack", role["pp"])}">{esc(role["pd"])}</a></p>' if role else ''}
    {_nav()}'''
        out[path.lstrip("/") + "index.html"] = render_page(
            shell, path=path,
            title=clip(f'{area["id"]} · {area["title"]} — planning area', 70),
            description=clip(area.get("purpose") or area["title"], 155),
            body=body,
            jsonld=[_breadcrumbs(base, [("Catalogue", "/"), ("Plan", "/plan/"), (area["id"], path)])],
            base=base,
        ).encode("utf-8")

    # ---------------------------------------------------------------- the list views
    area_links = "".join(
        f'<li><a href="{slug_path("area", area["id"])}">{esc(area["id"])} {esc(area["title"])}</a> '
        f'<span class="fine">layer {area["layer"]} · {esc(area.get("roleLabel") or "")}</span></li>'
        for area in catalogue["areas"]
    )
    role_links = "".join(
        f'<li><a href="{slug_path("role", role["id"])}">{esc(role["id"])} {esc(role["role"])}</a> '
        f'<span class="fine">{esc(role["family"])} · {esc(role["pp"])}-20</span></li>'
        for role in catalogue["roles"]
    )
    simple = {
        "packs": ("Capability packs", f'{counts["packs"]} packs of twenty repositories each, by capability domain.',
                  f'<ol class="seo-list">{pack_links}</ol>'),
        "roles": ("Roles", f'{counts["roles"]} roles, each with a primary pack and an adjacent one.',
                  f'<ol class="seo-list">{role_links}</ol>'),
        "plan": ("Plan", f'The {counts["areas"]} areas of the App Planning Master System, offline.',
                 f'<ol class="seo-list">{area_links}</ol>'),
        "about": ("About, licences and limits",
                  "What this catalogue is, what it is not, and how each row was verified.",
                  '<p>Every row carries the licence GitHub reports, whether the repository is active, '
                  'dormant or archived, the catalogue\'s own quality signal, and the date it was verified. '
                  'A listing is not an endorsement: nothing here was executed.</p>'
                  '<p>No accounts, no analytics, no network calls at runtime. The app works offline and '
                  'your saved rows stay on your device.</p>'),
        "more": ("More", "Audit, comparison, saved rows and this install.",
                 '<p>This view is built from your own device. Open the app to see it.</p>'),
        "audit": ("Capability audit", "Which capability domains your roles engage, and which are uncovered.",
                  '<p>This view is built from your own device. Open the app to run it.</p>'),
        "compare": ("Compare repositories", "Up to four rows side by side.",
                    '<p>This view is built from your own device. Open the app to see it.</p>'),
        "saved": ("Saved", "The rows you kept.",
                  '<p>This view is built from your own device. Open the app to see it.</p>'),
        # The app sends searches here, so the path has to exist; there is nothing to index in a
        # result page, and the catalogue page is the one worth ranking.
        "search": ("Search the catalogue",
                   "Ask in your own words; the ranking is the same one the command line uses.",
                   '<p>The search runs on your device, over 267 dated rows. '
                   '<a href="/">Open the catalogue</a> to ask it.</p>'),
    }
    for view, (title, description, body) in simple.items():
        path = f"/{view}/"
        out[f"{view}/index.html"] = render_page(
            shell, path=path,
            title=clip(f"{title} — {SITE_NAME}", 70),
            description=clip(description, 155),
            body=f'<div class="view-head"><div><h2>{esc(title)}</h2><p>{esc(description)}</p></div></div>{body}{_nav()}',
            jsonld=[_breadcrumbs(base, [("Catalogue", "/"), (title, path)])],
            base=base, noindex=view in NOINDEX,
        ).encode("utf-8")

    return out


def sitemap(catalogue: dict, base: str, extra_paths: Iterable[str] = ()) -> Optional[bytes]:
    """Every indexable page. Skipped without a base URL: sitemap locations must be absolute."""
    if not base:
        return None
    lastmod = catalogue["generated"]
    paths = ["/", "/packs/", "/roles/", "/plan/", "/about/"]
    paths += [slug_path("repo", row["s"]) for row in catalogue["rows"]]
    paths += [slug_path("pack", pack["code"]) for pack in catalogue["packs"]]
    paths += [slug_path("role", role["id"]) for role in catalogue["roles"]]
    paths += [slug_path("area", area["id"]) for area in catalogue["areas"]]
    paths += list(extra_paths)
    seen, lines = set(), []
    for path in paths:
        if path in seen:
            continue
        seen.add(path)
        lines.append(f"  <url><loc>{esc(base + path)}</loc><lastmod>{lastmod}</lastmod></url>")
    body = ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + "\n".join(lines) + "\n</urlset>\n")
    return body.encode("utf-8")


def site_origin(shell: str, base: str) -> str:
    """Record the public origin for the installed app, which has no address bar to copy from."""
    base = (base or "").rstrip("/")
    if not base:
        return shell
    return shell.replace(
        '<meta name="description"',
        f'<meta name="site-origin" content="{html.escape(base, quote=True)}">\n<meta name="description"',
        1,
    )


def not_found(shell: str, base: str = "") -> bytes:
    """A 404 that belongs to the app: the host serves this file for an address no page owns."""
    body = ('<div class="view-head"><div><h2>That page is not in the catalogue</h2>'
            '<p class="lede">The address may be a typo, or a row that was removed when the catalogue '
            'was re-verified. Every row that exists has a path of its own.</p></div></div>'
            '<div class="card"><h3>Where to go instead</h3><ul class="seo-list">'
            '<li><a href="/">Search the catalogue</a> <span class="fine">267 dated, licence-checked rows</span></li>'
            '<li><a href="/packs/">The fourteen packs</a></li>'
            '<li><a href="/roles/">The 53 roles</a></li>'
            '<li><a href="/plan/">The 72-area plan</a></li>'
            '</ul></div>'
            + _nav())
    return render_page(
        shell, path="/404.html", title=f"Page not found — {SITE_NAME}",
        description="That address is not a page in this catalogue. Search the rows, the packs, the roles or the plan.",
        body=body, base=base, noindex=True,
    ).encode("utf-8")


def robots(base: str) -> bytes:
    lines = ["User-agent: *", "Allow: /", "Disallow: /search", ""]
    if base:
        lines.append(f"Sitemap: {base}/sitemap.xml")
        lines.append("")
    return ("\n".join(lines)).encode("utf-8")
