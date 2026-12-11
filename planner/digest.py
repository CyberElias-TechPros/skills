"""The living plan: what changed since you last looked, and what needs a person now.

A plan that is re-read only when someone remembers is a plan that quietly rots. The digest is the
deterministic answer to "is this still true?" — built from the register the plan is judged against, so
it cannot flatter: every line is an item with a date and an owner, or a gate that is not open.

No model, no invention: if the register is empty the digest says so and lists the first gate.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta
from typing import Any, Dict, List, Optional

STALE_DAYS = 180      # the framework's re-confirmation window
DUE_SOON_DAYS = 14


def _today(today: Optional[str] = None) -> date:
    if not today:
        return date.today()
    return datetime.strptime(today, "%Y-%m-%d").date()


def _days(value: str, today: date) -> Optional[int]:
    try:
        return (today - datetime.strptime(str(value)[:10], "%Y-%m-%d").date()).days
    except (TypeError, ValueError):
        return None


def digest(plan: dict, register: Optional[dict] = None, *, today: Optional[str] = None,
           previous: Optional[dict] = None, signoffs: Optional[list] = None,
           areas: Optional[Dict[str, dict]] = None) -> Dict[str, Any]:
    from planner.review import review

    today_date = _today(today)
    result = review(plan, register or {}, today=today_date.isoformat())
    rows: List[dict] = []
    for gate in result.get("gates", []):
        for row in gate.get("rows", []):
            rows.append({**row, "gate": gate["id"], "gate_title": gate.get("title", "")})

    stale = [row for row in rows if row.get("state") in ("E", "D")
             and (_days(row.get("date"), today_date) or 0) > STALE_DAYS]
    overdue, due_soon = [], []
    for row in rows:
        if row.get("state") != "O":
            continue
        age = _days(row.get("date"), today_date)
        if age is None:
            overdue.append(row)
        elif age > 0:
            overdue.append(row)
        elif -DUE_SOON_DAYS <= age <= 0:
            due_soon.append(row)

    def urgency(row: dict) -> tuple:
        """Overdue beats blocked beats stale beats soon; then by gate order, then by item name."""
        if row in overdue:
            return (0, row["gate"], row["required"])
        if row.get("state") == "X":
            return (1, row["gate"], row["required"])
        if row in stale:
            return (2, row["gate"], row["required"])
        if row in due_soon:
            return (3, row["gate"], row["required"])
        return (4, row["gate"], row["required"])

    next_up = sorted(rows, key=urgency)[:5]
    next_up = [row for row in next_up if urgency(row)[0] < 4]

    gates = [{"id": gate["id"], "title": gate.get("title", ""), "verdict": gate.get("verdict"),
              "reasons": (gate.get("reasons") or [])[:2]}
             for gate in result.get("gates", [])]

    changes: Dict[str, Any] = {}
    if previous and areas:
        from planner.variants import compare
        delta = compare(previous, plan, areas, name="this version")
        changes = {"entering": [item["area"] for item in delta["entering"]],
                   "leaving": [item["area"] for item in delta["leaving"]],
                   "deferred": [item["area"] for item in delta["deferred"]],
                   "unknowns_resolved": len(delta["unknowns_resolved"]),
                   "unknowns_opened": len(delta["unknowns_opened"]),
                   "tiers_moved": delta.get("profile_changes") or {},
                   "identical": delta["identical"]}

    signs = signoffs or []
    approvals = [item for item in signs if item.get("decision") == "approve"]
    changes_requested = [item for item in signs if item.get("decision") == "changes"]

    summary = {
        "blocked_items": len([row for row in rows if row.get("state") == "X"]),
        "open_items": len([row for row in rows if row.get("state") == "O"]),
        "stale_items": len(stale),
        "overdue_items": len(overdue),
        "gates_open": len([gate for gate in gates if gate["verdict"] in ("open", "pass")]),
        "gates_blocked": len([gate for gate in gates if gate["verdict"] not in ("open", "pass")]),
        "first_gate_not_open": result.get("summary", {}).get("first_gate_not_open"),
        "signoffs": len(signs),
        "approvals": len(approvals),
        "changes_requested": len(changes_requested),
        "evidence_recorded": bool(register),
    }

    return {
        "idea": plan.get("idea", ""),
        "today": today_date.isoformat(),
        "profile": (plan.get("profile") or {}).get("card", ""),
        "counts": plan.get("counts", {}),
        "summary": summary,
        "gates": gates,
        "next": [{"gate": row["gate"], "item": row["required"], "state": row.get("state"),
                  "why": (row.get("reasons") or ["needs evidence"])[0],
                  "owner": row.get("owner", ""), "date": row.get("date", "")} for row in next_up],
        "stale": [{"gate": row["gate"], "item": row["required"], "date": row.get("date"),
                   "days": _days(row.get("date"), today_date)} for row in stale][:10],
        "signoffs": [{"name": item.get("name", ""), "role": item.get("role", ""),
                      "decision": item.get("decision", ""), "created_at": item.get("created_at", "")}
                     for item in signs][-5:],
        "changes": changes,
    }


def render_markdown(data: dict) -> str:
    summary = data.get("summary", {})
    lines = [f"# Is this plan still true? — {data.get('today')}", ""]
    if data.get("idea"):
        lines += [f"> {data['idea']}", ""]
    if not summary.get("evidence_recorded"):
        lines += ["No evidence register is saved against this plan, so nothing below can be checked.",
                  "Every gate is reported as blocked until someone records what is true.", ""]
    lines.append(f"**{summary.get('gates_open', 0)} gates open · {summary.get('gates_blocked', 0)} not · "
                 f"{summary.get('open_items', 0)} items open · {summary.get('blocked_items', 0)} absent · "
                 f"{summary.get('stale_items', 0)} evidence older than {STALE_DAYS} days**")
    if summary.get("first_gate_not_open"):
        lines.append(f"First gate not open: **{summary['first_gate_not_open']}**")
    lines.append("")

    if data.get("next"):
        lines += ["## Needs a person now", ""]
        for item in data["next"]:
            owner = f" — {item['owner']}" if item.get("owner") else " — no owner"
            when = f", due {item['date']}" if item.get("date") else ""
            lines.append(f"- **{item['gate']} · {item['item']}** ({item.get('state')}{when}){owner}: {item['why']}")
        lines.append("")

    if data.get("stale"):
        lines += [f"## Evidence to re-confirm (older than {STALE_DAYS} days)", ""]
        for item in data["stale"]:
            lines.append(f"- {item['gate']} · {item['item']} — recorded {item['date']} ({item['days']} days ago)")
        lines.append("")

    changes = data.get("changes") or {}
    if changes and not changes.get("identical"):
        lines += ["## What moved since the previous version", ""]
        for label, key in (("Entered scope", "entering"), ("Left scope", "leaving"), ("Deferred", "deferred")):
            if changes.get(key):
                lines.append(f"- {label}: {', '.join(changes[key])}")
        if changes.get("unknowns_resolved") or changes.get("unknowns_opened"):
            lines.append(f"- Questions: {changes.get('unknowns_resolved', 0)} closed, "
                         f"{changes.get('unknowns_opened', 0)} opened")
        for axis, tiers in (changes.get("tiers_moved") or {}).items():
            lines.append(f"- {axis} moved {tiers[0]} → {tiers[1]}")
        lines.append("")
    elif changes:
        lines += ["## What moved since the previous version", "", "Nothing: the same answers give the same plan.", ""]

    if data.get("signoffs"):
        lines += ["## Who has read it", ""]
        for item in data["signoffs"]:
            decision = "approved" if item["decision"] == "approve" else "asked for changes"
            role = f" ({item['role']})" if item.get("role") else ""
            lines.append(f"- {item['name']}{role} {decision} on {str(item.get('created_at'))[:10]}")
        lines.append("")

    if data.get("gates"):
        lines += ["## Gates", ""]
        for gate in data["gates"]:
            lines.append(f"- **{gate['id']} · {gate['title']}** — {gate['verdict']}"
                         + (f": {'; '.join(gate['reasons'])}" if gate.get("reasons") else ""))
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"
