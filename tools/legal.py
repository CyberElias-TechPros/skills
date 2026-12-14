"""The pages a launch is judged on: privacy, terms, refunds, accessibility, licences.

They are generated from the documents in `docs/`, so the page a reviewer reads and the file a
maintainer edits cannot drift. The Markdown here is deliberately a small subset — headings,
paragraphs, lists, bold, code, links, quotes — because a policy page needs no more and a hand-rolled
renderer that supports everything is a liability.

`{{domain}}` in a source document is replaced with the host from `site.config.json` (`baseUrl`), so
`privacy@example.com` is right on every deployment without editing the text.
"""
from __future__ import annotations

import html
import os
import re
from typing import Optional
from urllib.parse import urlparse

from tools import prerender

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# (slug, nav title, page title, description, source document)
PAGES = [
    ("privacy", "Privacy", "Privacy",
     "What the offline app and the hosted planner collect, why they collect it, and how to export or "
     "delete it.", "docs/legal/privacy.md"),
    ("terms", "Terms", "Terms of service",
     "The rules for using the catalogue and the hosted planner, in plain language.",
     "docs/legal/terms.md"),
    ("refunds", "Refunds", "Refund policy",
     "Cancelling, renewing, and getting an unexpected charge refunded.",
     "docs/legal/refunds.md"),
    ("accessibility", "Accessibility", "Accessibility",
     "What has been tested against WCAG 2.2 AA, what has not, and how to report a barrier.",
     "docs/legal/accessibility.md"),
    ("licences", "Licences", "Licences and attribution",
     "MIT for code, CC BY 4.0 for documents and catalogue data, and what stays third-party.",
     "docs/legal/licences.md"),
]

PATHS = ["/" + slug + "/" for slug, *_rest in PAGES]

_INLINE_CODE = re.compile(r"`([^`]+)`")
_INLINE_BOLD = re.compile(r"\*\*(.+?)\*\*")
_INLINE_LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
_HEADING = re.compile(r"^(#{1,4})\s+(.*)$")
_BULLET = re.compile(r"^[-*]\s+(.*)$")
_NUMBERED = re.compile(r"^\d+\.\s+(.*)$")


def _inline(text: str) -> str:
    out = html.escape(text, quote=False)
    out = _INLINE_CODE.sub(r"<code>\1</code>", out)
    out = _INLINE_BOLD.sub(r"<strong>\1</strong>", out)

    def link(match: re.Match) -> str:
        label, href = match.group(1), match.group(2)
        external = href.startswith(("http://", "https://"))
        attrs = ' rel="noopener noreferrer"' if external else ""
        return f'<a href="{href}"{attrs}>{label}</a>'

    return _INLINE_LINK.sub(link, out)


def markdown_html(text: str) -> str:
    """A small, predictable subset. Unknown constructs stay visible text rather than vanishing."""
    blocks: list[str] = []
    paragraph: list[str] = []
    items: list[str] = []
    ordered = False
    quote: list[str] = []
    code: list[str] = []
    in_code = False

    def flush_paragraph() -> None:
        if paragraph:
            blocks.append("<p>" + _inline(" ".join(paragraph)) + "</p>")
            paragraph.clear()

    def flush_list() -> None:
        if items:
            tag = "ol" if ordered else "ul"
            blocks.append(f"<{tag}>" + "".join(f"<li>{_inline(item)}</li>" for item in items) + f"</{tag}>")
            items.clear()

    def flush_quote() -> None:
        if quote:
            blocks.append("<blockquote><p>" + _inline(" ".join(quote)) + "</p></blockquote>")
            quote.clear()

    for raw in text.splitlines():
        line = raw.rstrip()
        if line.strip().startswith("```"):
            if in_code:
                blocks.append("<pre><code>" + html.escape("\n".join(code)) + "</code></pre>")
                code.clear()
            in_code = not in_code
            continue
        if in_code:
            code.append(line)
            continue
        if not line.strip():
            flush_paragraph()
            flush_list()
            flush_quote()
            continue
        heading = _HEADING.match(line)
        if heading:
            flush_paragraph()
            flush_list()
            flush_quote()
            level = min(len(heading.group(1)) + 1, 4)  # the shell already owns the h1
            blocks.append(f"<h{level}>{_inline(heading.group(2))}</h{level}>")
            continue
        bullet = _BULLET.match(line)
        numbered = _NUMBERED.match(line)
        if bullet or numbered:
            flush_paragraph()
            flush_quote()
            kind_ordered = bool(numbered)
            if items and kind_ordered != ordered:
                flush_list()
            ordered = kind_ordered
            items.append((numbered or bullet).group(1))
            continue
        if line.startswith(">"):
            flush_paragraph()
            flush_list()
            quote.append(line.lstrip("> ").strip())
            continue
        flush_list()
        flush_quote()
        paragraph.append(line.strip())
    flush_paragraph()
    flush_list()
    flush_quote()
    if code:
        blocks.append("<pre><code>" + html.escape("\n".join(code)) + "</code></pre>")
    return "\n".join(blocks)


def _domain(base: str) -> str:
    host = urlparse(base).netloc if base else ""
    return host or "your-domain.example"


def _source(path: str) -> str:
    with open(os.path.join(ROOT, path), encoding="utf-8") as handle:
        return handle.read()


def pages(shell: str, base: str = "") -> dict[str, bytes]:
    """Every legal page, keyed by its path inside the bundle."""
    out: dict[str, bytes] = {}
    domain = _domain(base)
    for slug, _nav, title, description, source in PAGES:
        body = markdown_html(_source(source).replace("{{domain}}", domain))
        path = "/" + slug + "/"
        out[slug + "/index.html"] = prerender.render_page(
            shell,
            path=path,
            title=prerender.clip(f"{title} — {prerender.SITE_NAME}", 70),
            description=prerender.clip(
                description if len(description) >= 70
                else f"{description} The policy in full, generated from the repository source.", 155),
            body=(f'<div class="view-head"><div><h2>{prerender.esc(title)}</h2>'
                  f'<p>{prerender.esc(description)}</p></div></div>'
                  f'<article class="card prose">{body}</article>'
                  f'<p class="fine">This page is generated from <code>{source}</code> in the repository, '
                  f'so the published text and the source cannot disagree.</p>'
                  f'{prerender._nav()}'),
            jsonld=[prerender._breadcrumbs(base, [("Catalogue", "/"), (title, path)])],
            base=base,
        ).encode("utf-8")
    return out


def security_txt(base: str = "", expires: str = "2027-12-31") -> Optional[bytes]:
    """RFC 9116 file. Only written when an origin is configured: a Contact needs a real domain."""
    if not base:
        return None
    domain = _domain(base)
    lines = [
        f"Contact: mailto:security@{domain}",
        "Contact: https://github.com/CyberElias-TechPros/skills/security/advisories/new",
        f"Expires: {expires}T00:00:00.000Z",
        "Preferred-Languages: en",
        f"Canonical: {base.rstrip('/')}/.well-known/security.txt",
        "",
    ]
    return ("\n".join(lines)).encode("utf-8")
