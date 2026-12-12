"""A plan someone else can read: a token, a page, and a signature.

The page is rendered on the server so it works in a mail client's browser, on a phone, and when
printed for a board pack — no account, no JavaScript, no second implementation of the plan. What it
shows is the stored version, so a shared link cannot drift from what was generated.

Sign-off is deliberately plain: a name, an optional role, a decision and a note, recorded with a
timestamp. It is evidence that someone read this version, not a legal signature, and the page says so.
"""
from __future__ import annotations

import html

STYLE = """
:root { color-scheme: light; }
* { box-sizing: border-box; }
body { margin: 0; background: #f6f5f1; color: #1d1c1a;
  font: 16px/1.55 ui-sans-serif, -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }
main { max-width: 760px; margin: 0 auto; padding: 40px 22px 80px; }
header.doc { border-bottom: 1px solid #d9d6cd; padding-bottom: 18px; margin-bottom: 26px; }
h1 { font-size: 26px; line-height: 1.2; margin: 0 0 8px; letter-spacing: -.01em; }
h2 { font-size: 18px; margin: 34px 0 10px; }
h3 { font-size: 15px; margin: 22px 0 6px; }
p { margin: 0 0 12px; }
ul { margin: 0 0 12px; padding-left: 20px; }
.lede { color: #5a564e; }
.meta { font-size: 13px; color: #6b665d; }
.card { background: #fff; border: 1px solid #e2dfd6; border-radius: 10px; padding: 16px 18px; margin: 0 0 18px; }
.tag { display: inline-block; font-size: 12px; border: 1px solid #d9d6cd; border-radius: 999px;
  padding: 1px 9px; margin-right: 6px; color: #4c483f; }
table { width: 100%; border-collapse: collapse; font-size: 14px; }
th { text-align: left; font-size: 11px; text-transform: uppercase; letter-spacing: .07em;
  color: #6b665d; border-bottom: 1px solid #e2dfd6; padding: 7px 8px; }
td { border-bottom: 1px solid #eeece5; padding: 7px 8px; vertical-align: top; }
.state { font-weight: 600; }
.state-open, .state-pass { color: #1f6b3a; }
.state-blocked, .state-fail { color: #9a2f1e; }
.state-condition { color: #8a5a12; }
form { background: #fff; border: 1px solid #e2dfd6; border-radius: 10px; padding: 18px; margin-top: 14px; }
label { display: block; font-size: 13px; font-weight: 600; margin: 10px 0 4px; }
input[type=text], textarea, select { width: 100%; font: inherit; padding: 8px 10px;
  border: 1px solid #d9d6cd; border-radius: 8px; background: #fdfCFA; }
textarea { min-height: 80px; resize: vertical; }
button { font: inherit; font-weight: 600; background: #1d1c1a; color: #fff; border: 0;
  border-radius: 8px; padding: 10px 16px; margin-top: 14px; cursor: pointer; }
.signed { border-left: 3px solid #1f6b3a; padding: 6px 0 6px 12px; margin: 10px 0; font-size: 14px; }
footer { margin-top: 46px; font-size: 12px; color: #6b665d; border-top: 1px solid #d9d6cd; padding-top: 14px; }
"""


def esc(value) -> str:
    return html.escape("" if value is None else str(value), quote=True)


def _paragraphs(text: str) -> str:
    """Markdown-lite: paragraphs, `#` headings, `- ` lists, `**bold**`. Everything is escaped first.

    A full Markdown parser would be a dependency and an XSS surface; the document this renders is our
    own, so a small, predictable subset is the honest choice.
    """
    import re

    out: list[str] = []
    for block in re.split(r"\n\s*\n", (text or "").strip()):
        lines = [line.rstrip() for line in block.splitlines() if line.strip()]
        if not lines:
            continue
        if lines[0].startswith("#"):
            level = min(3, len(lines[0]) - len(lines[0].lstrip("#")))
            out.append(f"<h{level + 1}>{inline(lines[0].lstrip('# ').strip())}</h{level + 1}>")
            lines = lines[1:]
        if not lines:
            continue
        if all(line.lstrip().startswith(("- ", "* ")) for line in lines):
            items = "".join(f"<li>{inline(line.lstrip()[2:])}</li>" for line in lines)
            out.append(f"<ul>{items}</ul>")
            continue
        out.append("<p>" + "<br>".join(inline(line) for line in lines) + "</p>")
    return "\n".join(out)


def inline(text: str) -> str:
    import re

    safe = esc(text)
    safe = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", safe)
    safe = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", safe)
    safe = re.sub(r"`([^`]+)`", r"<code>\1</code>", safe)
    return safe


def _gates(plan: dict) -> str:
    rows = []
    for gate in plan.get("gates", []):
        items = gate.get("rows") or []
        blocked = sum(1 for row in items if (row.get("status_kind") or "") in ("required", "blocked"))
        rows.append(
            f"<tr><td><strong>{esc(gate.get('id'))}</strong><div class='meta'>{esc(gate.get('title'))}</div></td>"
            f"<td>{esc(gate.get('question'))}</td>"
            f"<td>{len(items)} item{'s' if len(items) != 1 else ''}"
            f"<div class='meta'>{blocked} start blocked</div></td></tr>")
    return ("<h2>The gates this plan is judged at</h2><p class='meta'>Each gate is a question. The plan "
            "answers it with evidence, not opinion.</p><table><thead><tr><th>Gate</th><th>Question</th>"
            "<th>Evidence</th></tr></thead><tbody>" + "".join(rows) + "</tbody></table>")


def _signoff_form(token: str) -> str:
    return f"""
<form method="post" action="/s/{esc(token)}/sign">
  <h2 style="margin-top:0">Sign off on this version</h2>
  <p class="meta">Your name and decision are recorded against this exact version, with a timestamp.
    This is a record that you read it, not a legal signature.</p>
  <label for="name">Your name</label>
  <input id="name" type="text" name="name" required maxlength="80" autocomplete="name">
  <label for="role">Role (optional)</label>
  <input id="role" type="text" name="role" maxlength="80" placeholder="e.g. finance, clinical lead">
  <label for="decision">Decision</label>
  <select id="decision" name="decision">
    <option value="approve">I approve this version</option>
    <option value="changes">I want changes first</option>
  </select>
  <label for="note">Note (optional)</label>
  <textarea id="note" name="note" maxlength="2000" placeholder="What you are approving, or what must change"></textarea>
  <button type="submit">Record my decision</button>
</form>"""


def _receipts(signoffs: list) -> str:
    if not signoffs:
        return "<p class='meta'>Nobody has signed this version yet.</p>"
    items = []
    for item in signoffs:
        who = esc(item.get("name"))
        role = f" · {esc(item.get('role'))}" if item.get("role") else ""
        decision = "approved" if item.get("decision") == "approve" else "asked for changes"
        note = f"<div>{inline(item.get('note') or '')}</div>" if item.get("note") else ""
        items.append(f"<div class='signed'><strong>{who}</strong>{role} {decision} on "
                     f"{esc(str(item.get('created_at'))[:10])}{note}</div>")
    return "".join(items)


def render(token: str, share: dict, plan: dict, markdown: str, signoffs: list, *,
           can_sign: bool, message: str = "") -> str:
    title = share.get("title") or plan.get("idea") or "A plan"
    counts = plan.get("counts") or {}
    profile = plan.get("profile") or {}
    card = profile.get("card") or ""
    note = (f"<div class='card' style='border-color:#8a5a12'>{esc(message)}</div>" if message else "")
    sign_block = ""
    if share.get("signoff"):
        sign_block = ("<h2>Sign-off</h2>" + _receipts(signoffs) + (_signoff_form(token) if can_sign else ""))
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>{esc(title)} · plan v{esc(share.get('number'))}</title>
<style>{STYLE}</style></head>
<body><main>
<header class="doc">
  <div class="meta">Read-only plan · version {esc(share.get('number'))} · shared {esc(str(share.get('created_at'))[:10])}</div>
  <h1>{esc(title)}</h1>
  <p class="lede">{esc(plan.get('idea'))}</p>
  <div>{f"<span class='tag'>{esc(card)}</span>" if card else ""}
    <span class="tag">{esc(counts.get('required', 0))} required areas</span>
    <span class="tag">{esc(len(plan.get('roles') or []))} roles</span>
    <span class="tag">{esc(len(plan.get('unknowns') or []))} open questions</span></div>
</header>
{note}
{_paragraphs(markdown)}
{_gates(plan)}
{sign_block}
<footer>Generated by the app planner from its framework engine, deterministically, from the answers
recorded with this version. This page is read-only: no account needed and nothing can be edited from
it. It contains no model claim that the document above does not repeat.</footer>
</main></body></html>"""
