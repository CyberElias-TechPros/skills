"""One real HTML page per view, plus the files answer engines and AI crawlers read.

The app renders in the browser and always will; that is what makes it work offline. But a hash route
is not a URL: `example.com/#/repo/gatling/gatling` is `example.com/` to a search engine and to every
chat app that tries to preview a link. So the build writes a document for each view — the row's facts,
its links, its structured data, guidance a person can act on — and the app takes over the moment its
script runs.

Alongside the pages it writes what a machine reader wants and a search engine respects: `llms.txt` and
`llms-full.txt` (the catalogue stated plainly, for answer engines), an Atom feed, a sitemap with real
`lastmod` dates, and a robots policy that welcomes AI crawlers instead of pretending they are not there.

Generated, never edited: `python3 tools/build_app.py` writes these into `app/www` and `--check` fails
if they are stale. Every page is stamped with the same build id as the assets it loads.
"""
from __future__ import annotations

import html
import json
import os
import re
from typing import Iterable, Optional

from tools import ads
from xml.sax.saxutils import escape as xml_escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
with open(os.path.join(ROOT, "identity.json"), encoding="utf-8") as _handle:
    IDENTITY = json.load(_handle)
SITE_NAME = IDENTITY["name"]
REPOSITORY = IDENTITY["repository"]
VIEWS = ["packs", "roles", "plan", "more", "audit", "compare", "saved", "about", "search", "faq"]
# Personal views: they hold whatever the reader typed or ticked, so they exist (a deep link must not
# 404) but they are not worth indexing.
NOINDEX = {"audit", "compare", "saved", "more", "search"}
# Pages a reader can land on that are not views of the catalogue data.
EXTRA_PAGES = ("faq",)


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


def _url(base: str, path: str) -> str:
    """Absolute when an origin is configured, root-relative until then (still a valid canonical)."""
    return f"{base}{path}" if base else path


def _article(noun: str) -> str:
    return ("an " if noun[:1].lower() in "aeiou" else "a ") + noun


# --------------------------------------------------------------------------- shell surgery

_TITLE = re.compile(r"<title>.*?</title>", re.S)
_DESCRIPTION = re.compile(r'<meta name="description" content="[^"]*">')
_OG_TITLE = re.compile(r'<meta property="og:title" content="[^"]*">')
_OG_DESCRIPTION = re.compile(r'<meta property="og:description" content="[^"]*">')
_OG_TYPE = re.compile(r'<meta property="og:type" content="[^"]*">')
_NOSCRIPT = re.compile(r"<noscript>.*?</noscript>", re.S)

ROBOTS_INDEX = "index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1"


def render_page(shell: str, *, path: str, title: str, description: str, body: str,
                jsonld: Optional[Iterable[dict]] = None, base: str = "",
                noindex: bool = False, og_type: str = "article", modified: str = "",
                extra_head: Optional[Iterable[str]] = None) -> str:
    """Take the app's shell and return a document that says what this view is."""
    out = shell
    out = _NOSCRIPT.sub("", out)
    out = _TITLE.sub(f"<title>{esc(title)}</title>", out, count=1)
    out = _DESCRIPTION.sub(f'<meta name="description" content="{esc(description)}">', out, count=1)
    out = _OG_TITLE.sub(f'<meta property="og:title" content="{esc(title)}">', out, count=1)
    out = _OG_DESCRIPTION.sub(f'<meta property="og:description" content="{esc(description)}">', out, count=1)
    out = _OG_TYPE.sub(f'<meta property="og:type" content="{esc(og_type)}">', out, count=1)

    canonical = _url(base, path)
    head = [
        f'<link rel="canonical" href="{esc(canonical)}">',
        f'<meta name="robots" content="{"noindex,follow" if noindex else ROBOTS_INDEX}">',
        f'<meta property="og:site_name" content="{esc(SITE_NAME)}">',
        '<meta property="og:locale" content="en">',
        '<meta name="author" content="CyberElias TechPros">',
        '<meta name="twitter:card" content="summary">',
        f'<meta name="twitter:title" content="{esc(title)}">',
        f'<meta name="twitter:description" content="{esc(description)}">',
    ]
    if base:
        head.append(f'<meta property="og:url" content="{esc(canonical)}">')
        head.append(f'<meta property="og:image" content="{esc(base)}/icons/icon-512.png">')
        head.append(f'<meta property="og:image:alt" content="{esc(SITE_NAME)} icon">')
        head.append(f'<meta name="twitter:image" content="{esc(base)}/icons/icon-512.png">')

    page = {
        "@context": "https://schema.org", "@type": "WebPage",
        "name": title, "description": description, "inLanguage": "en",
        "isPartOf": {"@type": "WebSite", "name": SITE_NAME, "url": _url(base, "/")},
        "publisher": {"@type": "Organization", "name": SITE_NAME, "url": _url(base, "/")},
    }
    if base:
        page["url"] = canonical
        page["@id"] = f"{canonical}#page"
    if modified:
        page["dateModified"] = modified
    head.append(f'<script type="application/ld+json">{_json(page)}</script>')
    for block in (jsonld or []):
        head.append(f'<script type="application/ld+json">{_json(block)}</script>')
    for line in (extra_head or []):
        head.append(line)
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


# --------------------------------------------------------------------------- shared fragments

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
        ("Quality", f"Q{esc(row['q'])} of 5"),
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


def planner_url() -> str:
    """Where the planner deployment lives, from `site.config.json` → `plannerUrl`."""
    try:
        with open(os.path.join(ROOT, "site.config.json"), encoding="utf-8") as handle:
            return str(json.load(handle).get("plannerUrl") or "").strip().rstrip("/")
    except (OSError, ValueError):
        return ""


def _link(label: str, href: str) -> str:
    return f'<a href="{esc(href)}">{esc(label)}</a>'


def _nav(planner: Optional[str] = None) -> str:
    """One navigation, authored in `identity.json`, with the planner appended when configured."""
    if planner is None:
        planner = planner_url()
    parts = [_link(item["label"], item["href"]) for item in IDENTITY["catalogueNav"]]
    trust = [item for item in IDENTITY["footer"]["trust"] if item["label"] in ("Privacy", "Terms", "Accessibility", "Licences")]
    parts += [_link(item["label"], item["href"]) for item in trust]
    if planner:
        parts.append(_link(IDENTITY["planner"], planner))
    return '<p class="fine">' + " · ".join(parts) + "</p>"


def configure_shell(shell: str, planner: str, ads_client: Optional[str] = None,
                    ads_slot: Optional[str] = None) -> str:
    """Reveal the planner and ad wiring in the app shell when they are configured.

    The shell ships hidden rather than pointing at a URL or a network that may not exist; a visible
    link to a deployment that is not there is worse than no link, and an ad unit on a site with no
    publisher is a request that cannot succeed.
    """
    if ads_client is None or ads_slot is None:
        settings = ads.current()
        ads_client = ads_client if ads_client is not None else settings["client"]
        ads_slot = ads_slot if ads_slot is not None else settings["slot"]
    client = ads.normalize(ads_client or "")
    slot = (ads_slot or "").strip()
    if planner:
        shell = shell.replace('<a data-planner-link href="#" hidden>',
                              f'<a data-planner-link href="{esc(planner)}">')
        shell = shell.replace('<nav class="foot-col" data-planner-column hidden>',
                              '<nav class="foot-col" data-planner-column>')
    if client:
        shell = shell.replace('<a data-ad-settings href="#" hidden>',
                              '<a data-ad-settings href="#">')
    if client:
        # AdSense's site-verification tag: a real publisher id in the head, which is also how a
        # reviewer confirms the site is the one the account claims.
        shell = shell.replace("</head>",
                              f'<meta name="google-adsense-account" content="{esc(client)}">\n</head>', 1)
        # Only widen the policy when there is something to load. A meta-delivered policy ignores
        # `frame-ancestors`, so the header in vercel.json remains the one that enforces framing.
        shell = re.sub(r'(<meta http-equiv="Content-Security-Policy" content=")[^"]*(")',
                       lambda m: m.group(1) + ads.csp(client) + m.group(2), shell, count=1)
    shell = ads.apply_to_shell(shell, client, slot)
    return shell


# --------------------------------------------------------------------------- row guidance

_LICENCE_CAVEAT = {
    "permissive": ("You plan to modify and redistribute it: keep the copyright and permission notice "
                   "with the copy, which is the whole obligation."),
    "weak": ("You plan to link it into closed code: file-level or library-level obligations still "
             "apply to the parts you change."),
    "strong": ("Your product cannot carry copyleft: this licence makes derivative work inherit the "
               "same terms, including the network-use clause on AGPL."),
    "unclear": ("You need certainty before shipping: GitHub reports NOASSERTION, so a person has to "
                "read the licence file before anyone reuses it."),
    "absent": ("You need permission to reuse it: no licence was found, and absent is not the same as "
               "public domain."),
    "docs": ("You are reusing prose: the licence covers the writing, not necessarily any code that "
             "shipped with it."),
}

_STATE_CAVEAT = {
    "archived": ("You need something maintained: the repository was archived by its owner, so it will "
                 "not receive fixes."),
    "dormant": ("You need recent fixes: it had not been pushed to for a while when the catalogue "
                "checked it, and that can mean either finished or abandoned."),
}


def _row_summary(row: dict) -> str:
    return (
        f"{row['s']} is {_article((row.get('t') or 'repository').lower())} for "
        f"{row['d'].lower()}, listed with a {row['l']} licence ({row['lc']}) and a catalogue quality "
        f"signal of Q{row['q']} of 5. It was {row['m']} when the catalogue checked it on {row['v']}."
    )


def _row_guidance(row: dict, area_count: int) -> str:
    use = [
        f"You are choosing {_article((row.get('t') or 'repository').lower())} for {row['d'].lower()} "
        f"and a {row['lc']} licence suits how you ship.",
        f"You want a project that was still {row['m']} on {row['v']}, rather than one that has "
        f"drifted since anyone looked.",
    ]
    if area_count:
        use.append(f"Your plan touches one of the {area_count} areas below and you want a starting "
                   f"point for it now.")
    think = [
        _LICENCE_CAVEAT.get(row["lc"], "Read the licence before you depend on it."),
        _STATE_CAVEAT.get(row["m"], f"You need a promise that it stays active: {row['m']} is a "
                                    f"snapshot from {row['v']}, not a commitment from the maintainer."),
    ]
    if row["q"] <= 2:
        think.append(f"You need a fully documented example: the catalogue rates this row Q{row['q']} "
                     f"of 5, which describes the row, not the code.")
    else:
        think.append("You need a security review: this row records metadata, and nothing here was "
                     "executed or audited.")
    think.append(f"You need a number you can rely on today: stars and last-push dates drift after "
                 f"{row['v']}, so re-check before you depend on them.")
    def listed(items: list[str]) -> str:
        return "".join(f"<li>{esc(item)}</li>" for item in items)

    return (f'<div class="card"><h3>Use it when</h3><ul class="seo-list">{listed(use)}</ul>'
            f'<h3>Think twice when</h3><ul class="seo-list">{listed(think)}</ul></div>')


def _row_citation(row: dict, base: str) -> str:
    link = _url(base, slug_path("repo", row["s"]))
    text = (f"{SITE_NAME}, “{row['n']}”, verified {row['v']}. {link} — licence as reported by "
            f"GitHub: {row['l']}.")
    return f'<div class="card"><h3>Cite this row</h3><p class="fine">{esc(text)}</p></div>'


def _related_rows(rows: list[dict], row: dict, limit: int = 5) -> list[dict]:
    mine = set(str(row.get("r", "")).split())
    scored = []
    for other in rows:
        if other["s"] == row["s"] or other["p"] != row["p"]:
            continue
        shared = len(mine & set(str(other.get("r", "")).split()))
        scored.append((shared, other["q"], other["n"].lower(), other))
    scored.sort(key=lambda item: (-item[0], -item[1], item[2]))
    return [item[3] for item in scored[:limit]]


# --------------------------------------------------------------------------- pages

def faq_items(catalogue: dict) -> list[tuple[str, str]]:
    """Questions a person actually asks before trusting a catalogue, answered from its own facts.

    The same strings feed the visible page and the FAQPage structured data, so the markup can never
    claim an answer the page does not show.
    """
    rows = []
    seen = set()
    for row in catalogue["rows"]:
        if row["s"] in seen:
            continue
        seen.add(row["s"])
        rows.append(row)
    counts = catalogue["counts"]
    generated = catalogue["generated"]
    permissive = sum(1 for row in rows if row["lc"] == "permissive")
    unclear = sum(1 for row in rows if row["lc"] in ("unclear", "absent"))
    archived = sum(1 for row in rows if row["m"] == "archived")
    return [
        ("What is the AI Skills directory?",
         f"The AI Skills directory is a dated, licence-checked catalogue of {counts['unique']} repositories "
         f"for {counts['roles']} roles, organised into {counts['packs']} capability packs, plus a "
         f"{counts['areas']}-area planning system for building an app. Every row carries the licence "
         f"GitHub reports, whether the repository is active, dormant or archived, and the date it was "
         f"verified — {generated} for this build. It works offline and needs no account."),
        ("Is it free?",
         f"Yes. There is no account, no payment and no analytics on the catalogue. {permissive} of the "
         f"{counts['unique']} rows are under a permissive licence and {archived} are archived; the "
         f"repositories keep their own licences, and the catalogue's own text and data are CC BY 4.0."),
        ("How do I know the rows are still accurate?",
         f"Each row shows the date it was verified, and this build was verified on {generated}. The "
         f"check is a script: it reads stars, licence, last-push date and archive status from the "
         f"GitHub API and rewrites the verification record. Those numbers drift, so the build warns "
         f"when the catalogue is more than 45 days old, and the honest answer is to re-run the check "
         f"rather than trust an old date."),
        ("How are repositories chosen and ranked?",
         "Search scores a handful of inspectable signals — pack alias, repository name, domain and "
         "description — weighted so a rare word outranks one that appears across a whole pack. "
         "Quality, maintenance state and archive status then adjust the total, and every hit can say "
         "why it matched. There is no embedding model, no network call and no hidden reranker: the "
         "corpus is these rows, and anything outside them is invisible until the catalogue is "
         "re-verified."),
        ("Does it work offline, and on a phone?",
         "Yes. The catalogue is a progressive web app that installs from the browser, and the same "
         "build ships as an Android app. The data is a single JSON file next to the page, the service "
         "worker keeps the pages and the catalogue available without a network, and the rows you save "
         "stay on your device."),
        ("Do I need an account?",
         "Not for the catalogue — it never asks for one. The planner product, which turns an app idea "
         "into a gated plan you can share and sign off, does have optional accounts; payments there "
         "are made on the web only, never inside the installed app."),
        ("What is the planning system?",
         f"It is the {counts['areas']}-area App Planning Master System: {counts['areas']} areas across "
         f"five layers, each with a purpose, a requirement, an acceptance test, its risks, the evidence "
         f"it expects and the role accountable for it. Areas are always required or conditional, and "
         f"the plan shows which of the {counts['roles']} roles signs each one."),
        ("What do the licence classes mean?",
         f"The class is a reading of the licence GitHub reports, not legal advice. {permissive} rows "
         f"are permissive (MIT, Apache-2.0, BSD); some are weak or strong copyleft, whose obligations "
         f"follow derivative work; {unclear} have no clear licence or none at all, which means ask "
         f"before you reuse. The row always shows the licence itself, so you can check it."),
        ("Can I quote or reuse the catalogue?",
         "Yes, with attribution. The prose and catalogue data are CC BY 4.0 and the code is MIT. Cite "
         "the row and its verification date — every row has a stable path and a citation line — and do "
         "not present the listing as an endorsement: nothing here was executed or security-audited."),
        ("Does it track me?",
         "No. There are no third-party scripts, no analytics, no external fonts or images and no "
         "network calls at runtime. Saved rows, comparisons and the theme live in your browser's local "
         "storage; the only server the site contacts is its own."),
        ("Who maintains it?",
         "CyberElias TechPros maintains the repository at "
         "github.com/CyberElias-TechPros/skills, which holds the generator, the verification record and "
         "the plan the catalogue describes. Bugs are reported in the public issue tracker; each row "
         "also has a link that opens an issue carrying its slug and date."),
    ]


def _faq_page(catalogue: dict, shell: str, base: str) -> tuple[str, bytes]:
    items = faq_items(catalogue)
    cards = "".join(
        f'<div class="card"><h3>{esc(question)}</h3><p>{esc(answer)}</p></div>'
        for question, answer in items
    )
    body = (f'<div class="view-head"><div><h2>Frequently asked questions</h2>'
            f'<p class="lede">What this catalogue is, how the rows were checked, what the licences '
            f'mean, and what it will not do — answered from the catalogue’s own data, verified '
            f'{esc(catalogue["generated"])}.</p></div></div>'
            f'{cards}<p class="fine"><a href="/">Search the catalogue</a> · '
            f'<a href="/about/">About and limits</a> · <a href="/plan/">The plan</a></p>')
    schema = {
        "@context": "https://schema.org", "@type": "FAQPage",
        "mainEntity": [{
            "@type": "Question", "name": question,
            "acceptedAnswer": {"@type": "Answer", "text": answer},
        } for question, answer in items],
    }
    path = "/faq/"
    page = render_page(
        shell, path=path,
        title=clip(f"Frequently asked questions — {SITE_NAME}", 60),
        description=clip(f"What AI Skills is, how {catalogue['counts']['unique']} rows were "
                         f"verified, what the licence classes mean, whether it works offline and what "
                         f"it will not do.", 155),
        body=body, jsonld=[schema, _breadcrumbs(base, [("Catalogue", "/"), ("FAQ", path)])],
        base=base, og_type="website", modified=catalogue["generated"],
    )
    return "faq/index.html", page.encode("utf-8")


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
    <div class="card"><h3>What this is</h3>
      <p>The AI Skills directory answers one question: which repository should I open for this job? It lists
      {counts["unique"]} repositories in {counts["packs"]} capability packs, each with the licence
      GitHub reports, its maintenance state, a quality signal and the date it was verified. The same
      rows feed {counts["roles"]} role pages and a {counts["areas"]}-area plan for building an app.</p>
      <p class="fine">It is a listing, not an endorsement: nothing here was executed, and the licences
      belong to the projects. See <a href="/faq/">the questions it answers</a> and
      <a href="/about/">the limits</a>.</p></div>
    <div class="card"><h3>Capability packs</h3><ol class="seo-list">{pack_links}</ol></div>
    <div class="card"><h3>Start somewhere</h3><ul class="seo-list">
      <li><a href="/roles/">Roles</a> <span class="fine">what each role opens first</span></li>
      <li><a href="/plan/">The plan</a> <span class="fine">{counts["areas"]} areas with acceptance tests</span></li>
      <li><a href="/faq/">FAQ</a> <span class="fine">verification, licences, offline, citations</span></li>
      <li><a href="/llms.txt">llms.txt</a> <span class="fine">this catalogue, stated for machine readers</span></li>
    </ul></div>
    {_nav()}'''
    home_schema = {
        "@context": "https://schema.org", "@type": "WebSite", "@id": _url(base, "/#website"),
        "name": SITE_NAME, "alternateName": "AI Skills catalogue",
        "description": f"A dated, licence-checked catalogue of {counts['unique']} repositories.",
        "inLanguage": "en", "license": "https://creativecommons.org/licenses/by/4.0/",
        "publisher": {"@type": "Organization", "name": "CyberElias TechPros",
                      "url": REPOSITORY, "sameAs": [REPOSITORY],
                      "logo": {"@type": "ImageObject",
                               "url": _url(base, "/icons/icon-512.png")}},
        **({"url": base} if base else {}),
        "potentialAction": {
            "@type": "SearchAction",
            "target": {"@type": "EntryPoint",
                       "urlTemplate": _url(base, "/?q={search_term_string}")},
            "query-input": "required name=search_term_string",
        },
    }
    home_head = ['<link rel="alternate" type="application/json" href="/data/catalogue.json" '
                 'title="The catalogue as JSON">',
                 '<link rel="alternate" type="text/plain" href="/llms.txt" title="llms.txt">']
    if base:
        home_head.append('<link rel="alternate" type="application/atom+xml" href="/feed.xml" '
                         'title="Newest verified rows">')
    out["index.html"] = render_page(
        shell, path="/",
        title=clip(f"{SITE_NAME} — {counts['unique']} dated, licence-checked repositories", 60),
        description=clip(f"{counts['unique']} repositories, {counts['roles']} roles and a "
                         f"{counts['areas']}-area plan, each row licence-checked and verified on {generated}. Offline.", 155),
        body=home_body,
        jsonld=[home_schema, {
            "@context": "https://schema.org", "@type": "ItemList", "name": "Capability packs",
            "numberOfItems": len(catalogue["packs"]),
            "itemListElement": [{
                "@type": "ListItem", "position": index + 1, "name": pack["domain"],
                "url": _url(base, slug_path("pack", pack["code"])),
            } for index, pack in enumerate(catalogue["packs"])],
        }],
        base=base, og_type="website", modified=generated, extra_head=home_head,
    ).encode("utf-8")

    # ---------------------------------------------------------------- a repository
    for row in rows:
        path = slug_path("repo", row["s"])
        area_ids = [area for area in str(row.get("r", "")).split() if area in areas]
        area_links = "".join(
            f'<a class="chip small" href="{slug_path("area", area)}">{esc(area)} · {esc(areas[area]["title"])}</a>'
            for area in area_ids
        )
        related = _related_rows(rows, row)
        related_html = "".join(
            f'<li><a href="{slug_path("repo", other["s"])}">{esc(other["n"])}</a> '
            f'<span class="fine">{esc(other["s"])} · {esc(other["l"])} · {esc(other["m"])} · Q{other["q"]}</span></li>'
            for other in related
        )
        body = f'''<div class="view-head"><div><h2>{esc(row["n"])}</h2>
      <p class="mono-line">{esc(row["s"])} · {esc(row["d"])} · pack {esc(row["p"])}-20</p></div></div>
    <div class="card"><h3>At a glance</h3><p>{esc(_row_summary(row))}</p></div>
    <div class="card">{_row_facts(row)}
      <p style="margin-top:12px"><a class="btn primary" href="{esc(row["u"])}" rel="noopener noreferrer">Open on GitHub</a></p>
    </div>
    {f'<div class="card"><h3>What the catalogue says it is</h3><p>{esc(row["desc"])}</p></div>' if row.get("desc") else ''}
    {_row_guidance(row, len(area_ids))}
    {f'<div class="card"><h3>Planning areas it can serve ({len(area_ids)})</h3><div class="chips wrap">{area_links}</div></div>' if area_ids else ''}
    {f'<div class="card"><h3>Related rows in {esc(row["p"])}-20</h3><ul class="seo-list">{related_html}</ul></div>' if related_html else ''}
    {_row_citation(row, base)}
    <p class="fine">Pack: <a href="{slug_path("pack", row["p"])}">{esc(row["p"])}-20</a> ·
      <a href="/packs/">all packs</a> · <a href="/">search the catalogue</a> ·
      <a href="/faq/">what the columns mean</a></p>'''
        out[path.lstrip("/") + "index.html"] = render_page(
            shell, path=path,
            title=clip(f'{row["s"]} — {row["l"]}', 60),
            description=clip(
                (f'{row["n"]}: {row["desc"]}' if row.get("desc")
                 else f'{row["s"]} is {_article((row.get("t") or "repository").lower())} for '
                      f'{row["d"].lower()}.')
                + f' {row["l"]} licence ({row["lc"]}), {row["m"]}, Q{row["q"]} of 5, verified {row["v"]}.', 155),
            body=body,
            jsonld=[{
                "@context": "https://schema.org", "@type": "SoftwareSourceCode",
                "name": row["n"], "codeRepository": row["u"],
                "programmingLanguage": row.get("t") or "Software",
                "license": row["l"], "dateModified": row["v"],
                "isPartOf": {"@type": "CollectionPage", "name": f'{row["d"]} ({row["p"]}-20)',
                             "url": _url(base, slug_path("pack", row["p"]))},
                "author": {"@type": "Organization", "name": row["s"].split("/")[0],
                           "url": f"https://github.com/{row['s'].split('/')[0]}"},
                **( {"description": clip(row["desc"], 300)} if row.get("desc") else {}),
            }, _breadcrumbs(base, [("Catalogue", "/"), (f"{row['p']}-20", slug_path("pack", row["p"])), (row["s"], path)])],
            base=base, modified=row["v"],
        ).encode("utf-8")

    # ---------------------------------------------------------------- a pack
    for pack in catalogue["packs"]:
        path = slug_path("pack", pack["code"])
        pack_rows = [row for row in rows if row["p"] == pack["code"]]
        pack_roles = [role for role in catalogue["roles"] if pack["code"] in (role["pp"], role["sp"])]
        body = f'''<div class="view-head"><div><h2>{esc(pack["domain"])}</h2>
      <p>{esc(pack["code"])}-20 · {pack["count"]} repositories · {round(pack["permissive"] / pack["count"] * 100)}% permissive
      · {pack["archived"]} archived</p></div></div>
    <p class="lede">{pack["count"]} repositories for {esc(pack["domain"].lower())}, chosen for the work
      rather than for their star count, each licence-checked and verified {esc(generated)}. Semver not
      included: every row has the real thing.</p>
    {_row_list(pack_rows)}
    <p class="fine">Roles that use this pack: {" · ".join(f'<a href="{slug_path("role", role["id"])}">{esc(role["id"])} {esc(role["role"])}</a>' for role in pack_roles)}</p>
    {_nav()}'''
        out[path.lstrip("/") + "index.html"] = render_page(
            shell, path=path,
            title=clip(f'{pack["domain"]} — {pack["code"]}-20 repositories', 60),
            description=clip(f'{pack["count"]} repositories for {pack["domain"].lower()}: '
                             f'{pack["permissive"]} permissive, {pack["archived"]} archived, each licence-checked and dated {generated}.', 155),
            body=body,
            jsonld=[{
                "@context": "https://schema.org", "@type": "ItemList", "name": f'{pack["domain"]} ({pack["code"]}-20)',
                "numberOfItems": len(pack_rows),
                "itemListElement": [{
                    "@type": "ListItem", "position": index + 1, "name": row["n"],
                    "url": _url(base, slug_path("repo", row["s"])),
                } for index, row in enumerate(pack_rows)],
            }, {
                "@context": "https://schema.org", "@type": "CollectionPage",
                "name": f'{pack["domain"]} ({pack["code"]}-20)', "inLanguage": "en",
                "mainEntity": {"@type": "ItemList", "numberOfItems": len(pack_rows)},
                **({"url": _url(base, path)} if base else {}),
            }, _breadcrumbs(base, [("Catalogue", "/"), ("Packs", "/packs/"), (pack["domain"], path)])],
            base=base, modified=generated,
        ).encode("utf-8")

    # ---------------------------------------------------------------- a role
    for role in catalogue["roles"]:
        path = slug_path("role", role["id"])
        owned = [row for row in rows if row["p"] == role["pp"]]
        adjacent = [row for row in rows if role["sp"] and row["p"] == role["sp"]][:5]
        start = sorted(owned, key=lambda row: -row["q"])[:3]
        body = f'''<div class="view-head"><div><h2>{esc(role["role"])}</h2>
      <p>{esc(role["id"])} · {esc(role["family"])} · primary pack
      <a href="{slug_path("pack", role["pp"])}">{esc(role["pd"])}</a>
      {f'· adjacent <a href="{slug_path("pack", role["sp"])}">{esc(role["sd"])}</a>' if role["sp"] else ''}</p></div></div>
    <p class="lede">What {esc(role["role"].lower())} opens first: {len(owned)} repositories in
      {esc(role["pd"])} ({esc(role["pp"])}-20){f', plus {len(adjacent)} adjacent rows from {esc(role["sd"])}' if adjacent else ''}.
      Every row shows its licence, state and the date it was checked.</p>
    <div class="card"><h3>Start with</h3><ul class="seo-list">{"".join(f'<li><a href="{slug_path("repo", row["s"])}">{esc(row["n"])}</a> <span class="fine">{esc(row["l"])} · Q{row["q"]}</span></li>' for row in start)}</ul></div>
    <h3>Primary pack — {esc(role["pp"])}-20</h3>
    {_row_list(owned)}
    {f'<h3>Adjacent pack — {esc(role["sp"])}-20</h3>{_row_list(adjacent, numbered=False)}' if adjacent else ''}
    {_nav()}'''
        out[path.lstrip("/") + "index.html"] = render_page(
            shell, path=path,
            title=clip(f'{role["role"]} ({role["id"]}) — {len(owned)} repositories', 60),
            description=clip(f'The {len(owned)} repositories the {role["role"].lower()} role opens first, '
                             f'plus the adjacent {role["sd"]} pack. Licence-checked, verified {generated}.', 155),
            body=body,
            jsonld=[{
                "@context": "https://schema.org", "@type": "ItemList",
                "name": f'Repositories for the {role["role"]} role',
                "numberOfItems": len(owned),
                "itemListElement": [{
                    "@type": "ListItem", "position": index + 1, "name": row["n"],
                    "url": _url(base, slug_path("repo", row["s"])),
                } for index, row in enumerate(owned)],
            }, _breadcrumbs(base, [("Catalogue", "/"), ("Roles", "/roles/"), (role["role"], path)])],
            base=base, modified=generated,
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
        siblings = [other for other in catalogue["areas"]
                    if other["id"] != area["id"] and other.get("layer") == area.get("layer")][:8]
        sibling_html = " · ".join(
            f'<a href="{slug_path("area", other["id"])}">{esc(other["id"])} {esc(other["title"])}</a>'
            for other in siblings
        )
        body = f'''<div class="view-head"><div><h2>{esc(area["id"])} · {esc(area["title"])}</h2>
      <p>Layer {area["layer"]} · {"conditional" if area["type"] == "C" else "always required"}
      {f'· accountable <a href="{slug_path("role", role["id"])}">{esc(role["role"])}</a>' if role else ""}</p></div></div>
    {field_html}
    {f'<div class="card"><h3>Other areas in this layer</h3><p class="fine">{sibling_html}</p></div>' if sibling_html else ''}
    {f'<p class="fine">Pack: <a href="{slug_path("pack", role["pp"])}">{esc(role["pd"])}</a></p>' if role else ''}
    {_nav()}'''
        out[path.lstrip("/") + "index.html"] = render_page(
            shell, path=path,
            title=clip(f'{area["id"]} · {area["title"]} — planning area', 60),
            description=clip(
                (area.get("purpose") or area["title"])
                + f' Area {area["id"]} of the {counts["areas"]}-area plan, layer {area["layer"]}, '
                  f'accountable to {area.get("roleLabel") or "an owner"}.', 155),
            body=body,
            jsonld=[{
                "@context": "https://schema.org", "@type": "DefinedTerm",
                "name": f'{area["id"]} · {area["title"]}',
                "description": clip(area.get("purpose") or "", 300),
                "inDefinedTermSet": {"@type": "DefinedTermSet", "name": "App Planning Master System",
                                     "url": _url(base, "/plan/")},
                "termCode": area["id"],
            }, _breadcrumbs(base, [("Catalogue", "/"), ("Plan", "/plan/"), (area["id"], path)])],
            base=base, modified=generated,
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
                  'your saved rows stay on your device.</p>'
                  '<p>The catalogue is one half of this repository. The other is a planner: describe an '
                  'app idea and it returns a gated plan with acceptance tests, the role accountable for '
                  'each area, and a version you can diff, share and sign off. '
                  '<a href="/faq/">The FAQ</a> answers the questions both raise.</p>'),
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
        if len(description) < 70:
            description = (f'{description} Part of the {SITE_NAME} catalogue: '
                           f'{counts["unique"]} rows, verified {generated}.')
        out[f"{view}/index.html"] = render_page(
            shell, path=path,
            title=clip(f"{title} — {SITE_NAME}", 60),
            description=clip(description, 155),
            body=f'<div class="view-head"><div><h2>{esc(title)}</h2><p>{esc(description)}</p></div></div>{body}{_nav()}',
            jsonld=[_breadcrumbs(base, [("Catalogue", "/"), (title, path)])],
            base=base, noindex=view in NOINDEX, modified=generated,
        ).encode("utf-8")

    rel, content = _faq_page(catalogue, shell, base)
    out[rel] = content
    return out


def sitemap(catalogue: dict, base: str, extra_paths: Iterable[str] = ()) -> Optional[bytes]:
    """Every indexable page. Skipped without a base URL: sitemap locations must be absolute."""
    if not base:
        return None
    generated = catalogue["generated"]
    paths = [("/", generated), ("/packs/", generated), ("/roles/", generated),
             ("/plan/", generated), ("/about/", generated), ("/faq/", generated)]
    paths += [(slug_path("repo", row["s"]), row["v"]) for row in catalogue["rows"]]
    paths += [(slug_path("pack", pack["code"]), generated) for pack in catalogue["packs"]]
    paths += [(slug_path("role", role["id"]), generated) for role in catalogue["roles"]]
    paths += [(slug_path("area", area["id"]), generated) for area in catalogue["areas"]]
    paths += [(path, generated) for path in extra_paths]
    seen, lines = set(), []
    for path, lastmod in paths:
        if path in seen:
            continue
        seen.add(path)
        lines.append(f"  <url><loc>{esc(base + path)}</loc><lastmod>{esc(lastmod)}</lastmod></url>")
    body = ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            + "\n".join(lines) + "\n</urlset>\n")
    return body.encode("utf-8")


def feed(catalogue: dict, base: str, limit: int = 50) -> Optional[bytes]:
    """An Atom feed of recently verified rows. Skipped without an origin: entry ids must be IRIs."""
    if not base:
        return None
    rows = sorted(catalogue["rows"], key=lambda row: (row["v"], row["q"], row["n"].lower()), reverse=True)[:limit]
    updated = f"{catalogue['generated']}T00:00:00Z"
    entries = []
    for row in rows:
        link = f"{base}{slug_path('repo', row['s'])}"
        summary = clip(f'{row["l"]} licence ({row["lc"]}), {row["m"]}, quality Q{row["q"]} of 5. '
                       f'{(row.get("desc") or "").strip()}', 400)
        entries.append(
            "<entry>"
            f"<title>{xml_escape(row['n'])}</title>"
            f'<link href="{xml_escape(link)}"/>'
            f"<id>{xml_escape(link)}</id>"
            f"<updated>{xml_escape(row['v'])}T00:00:00Z</updated>"
            f"<summary>{xml_escape(summary)}</summary>"
            "</entry>"
        )
    body = ('<?xml version="1.0" encoding="utf-8"?>\n'
            '<feed xmlns="http://www.w3.org/2005/Atom">\n'
            f"<title>{xml_escape(SITE_NAME)} — newest verified rows</title>\n"
            f'<link href="{xml_escape(base)}/feed.xml" rel="self"/>\n'
            f'<link href="{xml_escape(base)}/"/>\n'
            f"<updated>{updated}</updated>\n"
            f"<id>{xml_escape(base)}/</id>\n"
            f"<author><name>{xml_escape(SITE_NAME)}</name></author>\n"
            + "\n".join(entries) + "\n</feed>\n")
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
    lines = ["# Search engines: everything public is indexable, ahead of /search, which is not.",
             "User-agent: *", "Allow: /", "Disallow: /search", ""]
    # Answer engines are the audience as much as search engines are. Allowing them explicitly is a
    # decision, not an oversight: the catalogue is free to read and quote with attribution.
    for agent in ("GPTBot", "OAI-SearchBot", "ClaudeBot", "Claude-User", "PerplexityBot",
                  "Google-Extended", "Applebot-Extended", "CCBot", "Bingbot",
                  # AdSense's crawler and the AdsBot that checks landing-page quality. Blocking
                  # them is a common and silent way to fail a review.
                  "Mediapartners-Google", "AdsBot-Google"):
        lines += [f"User-agent: {agent}", "Allow: /", "Disallow: /search", ""]
    lines += ["# A plain-text statement of the catalogue for machine readers: /llms.txt", ""]
    if base:
        lines.append(f"Sitemap: {base}/sitemap.xml")
        lines.append("")
    return ("\n".join(lines)).encode("utf-8")


# --------------------------------------------------------------------------- machine readers

def llms(catalogue: dict, base: str = "") -> bytes:
    """`llms.txt`: what this site is, what it is not, where the data is and how to cite it."""
    counts = catalogue["counts"]
    generated = catalogue["generated"]
    packs = "\n".join(
        f'- [{pack["domain"]}]({_url(base, slug_path("pack", pack["code"]))}): '
        f'{pack["count"]} repositories, {pack["permissive"]} permissive, {pack["archived"]} archived.'
        for pack in catalogue["packs"]
    )
    roles = ", ".join(f'[{role["role"]}]({_url(base, slug_path("role", role["id"]))})'
                      for role in catalogue["roles"])
    machine = ["- [catalogue.json](" + _url(base, "/data/catalogue.json") + "): the whole catalogue — rows, "
               "packs, roles, areas — as JSON. This is the source the pages are generated from.",
               "- [llms-full.txt](" + _url(base, "/llms-full.txt") + "): every row, pack, role and "
               "area in plain text."]
    if base:
        machine += [f"- [sitemap.xml]({base}/sitemap.xml): every indexable path, with lastmod dates.",
                    f"- [feed.xml]({base}/feed.xml): the most recently verified rows, as Atom."]
    else:
        machine += ["- sitemap.xml and feed.xml are written only when a canonical origin is configured, "
                    "because both must contain absolute URLs."]
    text = f"""# {SITE_NAME}

> A dated, licence-checked catalogue of {counts['unique']} repositories for {counts['roles']} roles,
> organised into {counts['packs']} capability packs, plus a {counts['areas']}-area planning system for
> building an app. Every row carries the licence GitHub reports, its maintenance state and the date it
> was verified — {generated} for this build. It works offline and needs no account.

Canonical origin: {base or "not configured in this build (site.config.json → baseUrl)"}

## What this site is
{counts['unique']} unique repositories, each with a stable page at /repo/<owner>/<name>/, a licence
class (permissive, weak, strong copyleft, unclear, absent, docs), a maintenance state (active, dormant,
archived), a quality signal from Q1 to Q5 describing the row rather than the code, and a verification
date. The rows are not executed or security-audited, and a listing is not an endorsement.

## Start here
- [The catalogue]({_url(base, "/")}): search {counts['unique']} rows in your own words, offline.
- [Frequently asked questions]({_url(base, "/faq/")}): verification, licences, offline use, citations.
- [About and limits]({_url(base, "/about/")}): what this is not.
- [The plan]({_url(base, "/plan/")}): {counts['areas']} areas with purpose, acceptance test and owner.
- [Roles]({_url(base, "/roles/")}): which repositories each role opens first.
- [Packs]({_url(base, "/packs/")}): the {counts['packs']} capability domains.

## Data and machine-readable views
{chr(10).join(machine)}

## Packs
{packs}

## Roles
{roles}

## Citation and licence
Cite a row as: {SITE_NAME}, “<owner>/<name>”, verified {generated}. <url of the row>. The prose and
catalogue data are CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/); the code is MIT. The
repositories keep their own licences, shown on every row.

## What it will not do
It does not know about anything outside these {counts['unique']} rows; new projects are invisible until
the catalogue is re-verified. It does not execute or audit the code it lists. Star counts, licences and
last-push dates drift after {generated}, so re-check before depending on them.
"""
    return text.encode("utf-8")


def llms_full(catalogue: dict, base: str = "") -> bytes:
    """`llms-full.txt`: the catalogue in plain text, one section per row, for retrieval and citation."""
    counts = catalogue["counts"]
    lines = [f"# {SITE_NAME} — full catalogue",
             "",
             f"{counts['unique']} repositories, {counts['roles']} roles, {counts['packs']} packs and "
             f"{counts['areas']} planning areas. Verified {catalogue['generated']}. "
             f"Licence of this document: CC BY 4.0. Cite with the verification date.",
             ""]
    seen = set()
    for row in catalogue["rows"]:
        if row["s"] in seen:
            continue
        seen.add(row["s"])
        lines += [f"## {row['s']}",
                  f"URL: {_url(base, slug_path('repo', row['s']))}",
                  f"Licence: {row['l']} ({row['lc']}) · State: {row['m']} · Quality: Q{row['q']} of 5 "
                  f"· Verified: {row['v']} · Pack: {row['p']}-20 ({row['d']})"]
        if row.get("t"):
            lines.append(f"Type: {row['t']}")
        if row.get("r"):
            lines.append(f"Planning areas: {row['r']}")
        if row.get("desc"):
            lines.append(f"Description: {' '.join(str(row['desc']).split())}")
        lines += [f"Repository: {row['u']}", ""]
    lines += ["## Packs", ""]
    for pack in catalogue["packs"]:
        lines.append(f"- {pack['code']}-20 · {pack['domain']}: {pack['count']} repositories, "
                     f"{pack['permissive']} permissive, {pack['archived']} archived. "
                     f"{_url(base, slug_path('pack', pack['code']))}")
    lines += ["", "## Roles", ""]
    for role in catalogue["roles"]:
        lines.append(f"- {role['id']} · {role['role']} ({role['family']}): primary {role['pp']}-20 "
                     f"({role['pd']})" + (f", adjacent {role['sp']}-20 ({role['sd']})" if role.get("sp") else "")
                     + f". {_url(base, slug_path('role', role['id']))}")
    lines += ["", "## Planning areas", ""]
    for area in catalogue["areas"]:
        lines.append(f"### {area['id']} · {area['title']}")
        lines.append(f"URL: {_url(base, slug_path('area', area['id']))}")
        if area.get("purpose"):
            lines.append(f"Purpose: {' '.join(str(area['purpose']).split())}")
        if area.get("requirement"):
            lines.append(f"Requirement: {' '.join(str(area['requirement']).split())}")
        if area.get("acceptance"):
            lines.append(f"Acceptance: {' '.join(str(area['acceptance']).split())}")
        if area.get("roleLabel"):
            lines.append(f"Accountable: {area['roleLabel']}")
        lines.append("")
    return ("\n".join(lines).rstrip() + "\n").encode("utf-8")
