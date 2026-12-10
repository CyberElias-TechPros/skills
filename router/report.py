"""Ecosystem report: what changed since last time, and what that means for the corpus.

The point of this module is the second edition. A static catalogue decays; a catalogue
that can show its own drift is useful. `snapshot()` records today's facts, `report()`
diffs them against the most recent earlier snapshot.
"""
from __future__ import annotations

import csv
import os
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Dict, List, Optional, Tuple

from .data import Catalogue, Row

SNAPSHOT_FIELDS = ["repo", "stars", "licence", "maintenance", "last_push", "verified"]


def _root(cat: Catalogue) -> str:
    """Snapshots and reports sit next to the data, so a packaged install writes locally."""
    return cat.base


def snapshots_dir(cat: Catalogue) -> str:
    return os.path.join(_root(cat), "snapshots")


def reports_dir(cat: Catalogue) -> str:
    return os.path.join(_root(cat), "reports")


def snapshot_path(cat: Catalogue, date: str) -> str:
    return os.path.join(snapshots_dir(cat), f"{date}.csv")


def write_snapshot(cat: Catalogue, date: Optional[str] = None) -> str:
    date = date or cat.verified_on()
    os.makedirs(snapshots_dir(cat), exist_ok=True)
    path = snapshot_path(cat, date)
    seen = {}
    for row in cat.rows:
        seen.setdefault(row.slug, row)
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=SNAPSHOT_FIELDS)
        writer.writeheader()
        for slug, row in sorted(seen.items()):
            writer.writerow({"repo": slug, "stars": cat.verification.get(slug, {}).get("stars", ""),
                             "licence": row.licence, "maintenance": row.maintenance,
                             "last_push": cat.verification.get(slug, {}).get("last_push", ""),
                             "verified": row.last_verified})
    return path


def load_snapshot(path: str) -> Dict[str, Dict[str, str]]:
    with open(path, newline="", encoding="utf-8") as handle:
        return {r["repo"]: r for r in csv.DictReader(handle)}


def previous_snapshot(cat: Catalogue, before: str) -> Optional[str]:
    folder = snapshots_dir(cat)
    if not os.path.isdir(folder):
        return None
    dates = sorted(f[:-4] for f in os.listdir(folder)
                   if f.endswith(".csv") and f[:-4] < before)
    return snapshot_path(cat, dates[-1]) if dates else None


@dataclass
class Drift:
    since: Optional[str]
    added: List[str]
    removed: List[str]
    archived: List[str]
    licence_changed: List[Tuple[str, str, str]]
    grew: List[Tuple[str, int, int]]
    stalled: List[str]


def diff(cat: Catalogue, date: Optional[str] = None) -> Drift:
    date = date or cat.verified_on()
    prev_path = previous_snapshot(cat, date)
    if not prev_path:
        return Drift(None, [], [], [], [], [], [])
    prev = load_snapshot(prev_path)
    now = load_snapshot(snapshot_path(cat, date)) if os.path.isfile(snapshot_path(cat, date)) else {}
    if not now:
        seen = {}
        for row in cat.rows:
            seen.setdefault(row.slug, row)
        now = {slug: {"repo": slug, "stars": cat.verification.get(slug, {}).get("stars", ""),
                      "licence": row.licence, "maintenance": row.maintenance,
                      "last_push": cat.verification.get(slug, {}).get("last_push", "")}
               for slug, row in seen.items()}
    added = sorted(set(now) - set(prev))
    removed = sorted(set(prev) - set(now))
    archived, lic, grew = [], [], []
    for slug in sorted(set(now) & set(prev)):
        a, b = prev[slug], now[slug]
        if b["maintenance"] == "archived" and a["maintenance"] != "archived":
            archived.append(slug)
        if (a["licence"] or "") != (b["licence"] or ""):
            lic.append((slug, a["licence"], b["licence"]))
        try:
            s0, s1 = int(a["stars"] or 0), int(b["stars"] or 0)
        except ValueError:
            continue
        if s0 and s1 and s1 != s0:
            grew.append((slug, s0, s1))
    grew.sort(key=lambda t: -(t[2] - t[1]))
    stalled = sorted(s for s in now if now[s]["maintenance"] == "dormant")
    return Drift(os.path.basename(prev_path)[:-4], added, removed, archived, lic, grew[:10], stalled)


def domain_stats(cat: Catalogue) -> List[Dict[str, object]]:
    buckets: Dict[str, List[Row]] = defaultdict(list)
    for row in cat.rows:
        buckets[cat.pack_of(row)].append(row)
    out = []
    for code, rows in buckets.items():
        uniq = {r.slug: r for r in rows}
        permissive = sum(1 for r in uniq.values() if r.permissive)
        out.append({
            "pack": code, "domain": rows[0].domain, "rows": len(rows), "unique": len(uniq),
            "permissive_pct": round(100 * permissive / len(uniq)) if uniq else 0,
            "archived": sum(1 for r in uniq.values() if r.maintenance == "archived"),
            "dormant": sum(1 for r in uniq.values() if r.maintenance == "dormant"),
            # registry.csv preserves pack order, whose first rows are the hand-picked openers
            "top": rows[:3],
        })
    return out


def render(cat: Catalogue, date: Optional[str] = None) -> str:
    date = date or cat.verified_on()
    drift = diff(cat, date)
    stats = domain_stats(cat)
    lic = Counter(r.licence for r in {x.slug: x for x in cat.rows}.values())
    health = Counter(r.maintenance for r in {x.slug: x for x in cat.rows}.values())
    uniq = {x.slug: x for x in cat.rows}

    lines = [
        f"# Directory report — {date}",
        "",
        f"*{len(cat.rows)} slots · {len(uniq)} unique repositories · generated by `skillrouter report`*",
        "",
        "## The corpus in one table",
        "",
        "| Metric | Value |",
        "|---|---|",
        f"| Repositories | {len(uniq)} |",
        f"| Active | {health.get('active', 0)} |",
        f"| Dormant | {health.get('dormant', 0)} |",
        f"| Archived | {health.get('archived', 0)} |",
        f"| Permissively licensed | {sum(1 for r in uniq.values() if r.permissive)} |",
        f"| Copyleft | {sum(1 for r in uniq.values() if r.copyleft)} |",
        f"| No licence detected | {sum(1 for r in uniq.values() if r.unlicensed)} |",
        "",
        "## By pack",
        "",
        "| Pack | Domain | Rows | Permissive | Archived | Dormant | Opener three (curated order) |",
        "|---|---|---:|---:|---:|---:|---|",
    ]
    for s in stats:
        top = "<br>".join(r.name for r in s["top"])
        lines.append(f"| `{s['pack']}-20` | {s['domain']} | {s['rows']} | {s['permissive_pct']}% | "
                     f"{s['archived']} | {s['dormant']} | {top} |")

    lines += ["", "The last row is the cross-cutting agent-skill pack: those repositories are tools for coding "
                  "agents, not a professional domain, and several of them also appear inside the domain packs.", "",
              "## Drift", ""]
    if not drift.since:
        lines += ["**First edition.** No earlier snapshot exists, so nothing can be compared yet. This is the "
                  "baseline: run `skillrouter report --write` again after the next verification and this section "
                  "becomes a diff.", ""]
    else:
        lines += [f"Compared with `{drift.since}`:", "",
                  f"- **Added:** {len(drift.added)}" + (f" — {', '.join(drift.added[:8])}" if drift.added else ""),
                  f"- **Removed:** {len(drift.removed)}" + (f" — {', '.join(drift.removed[:8])}" if drift.removed else ""),
                  f"- **Newly archived:** {len(drift.archived)}" + (f" — {', '.join(drift.archived)}" if drift.archived else ""),
                  f"- **Licence changed:** {len(drift.licence_changed)}"]
        for slug, was, now in drift.licence_changed[:8]:
            lines.append(f"  - `{slug}`: {was} → {now}")
        if drift.grew:
            lines += ["- **Star movement (top 10):**"]
            for slug, was, now in drift.grew:
                lines.append(f"  - `{slug}`: {was:,} → {now:,} ({now - was:+,})")
        lines += ["", f"**{len(drift.stalled)} dormant repositories** are still listed: "
                      f"{', '.join('`' + s + '`' for s in drift.stalled[:10])}"
                      + (" …" if len(drift.stalled) > 10 else "") + "." ]

    lines += ["", "## What this report cannot tell you", "",
              "- Whether any repository is **safe**. Nothing here was executed; see `audit/FINDINGS.md`.",
              "- Whether a star change means **quality**. Popularity moves; usefulness does not follow it.",
              "- Anything about repositories it **does not list**. The corpus is a curated budget of twenty per domain.",
              ""]
    return "\n".join(lines)


def write_report(cat: Catalogue, date: Optional[str] = None) -> str:
    date = date or cat.verified_on()
    os.makedirs(reports_dir(cat), exist_ok=True)
    write_snapshot(cat, date)
    path = os.path.join(reports_dir(cat), f"{date}.md")
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(render(cat, date))
    return path
