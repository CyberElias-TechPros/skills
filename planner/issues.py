"""The plan as work: one issue per area, with its evidence requirement attached.

A plan that stays a document is read once. An issue is opened, assigned, discussed and closed — and
every field the tracker needs is already computed: the area, what it obliges, the evidence that
closes it, the gate it blocks, and the role accountable for it. Nothing here invents a fact; it
re-arranges what the engine decided.

Three formats, because three tools are in use:

* **JSON** — GitHub, Jira and Linear all accept a list of objects; the field names follow the plan.
* **CSV** — the lowest common denominator every tracker imports without an integration.
* **Markdown** — for a team that lives in one document, grouped by the gate each item blocks.
"""
from __future__ import annotations

import csv
import io
import json
from typing import Dict, List, Optional

TEMPLATE = """### What the framework requires
{requirement}

### Evidence that closes it
{evidence}

### Acceptance
{acceptance}

### Why this area is in scope
{reasons}

### What goes wrong if it is skipped
{risks}

### Evidence register item
- [ ] artefact: …
- [ ] url: …
- [ ] date: …
- [ ] owner: {owner}

> Area {area} · gate {gate} · accountable role {role_label} ({role}) · plan {plan_id}
"""


def _gate_for(area_id: str, plan: dict) -> str:
    for gate in plan.get("gates", []):
        for row in gate.get("rows", []):
            if area_id in (row.get("areas") or []) and row.get("status", "").startswith("in scope"):
                return gate["id"]
    return ""


def _reasons(plan: dict, area_id: str) -> List[str]:
    raw = plan.get("reasons", {}).get(area_id) or []
    if isinstance(raw, str):
        return [raw]
    return [str(item) for item in raw]


def issues(plan: dict, areas: Dict[str, dict], plan_id: str = "plan",
           include_unknowns: bool = False, limit: int = 200) -> List[dict]:
    """One issue per area in scope, optionally one per unanswered question."""
    out: List[dict] = []
    for area_id in plan.get("required", [])[:limit]:
        area = areas.get(area_id)
        if not area:
            continue
        gate = _gate_for(area_id, plan)
        reasons = _reasons(plan, area_id)
        body = TEMPLATE.format(
            requirement=area.get("requirement", ""), evidence=area.get("evidence", ""),
            acceptance=area.get("acceptance", ""),
            reasons="\n".join(f"- {reason}" for reason in reasons) or "- in scope",
            risks=area.get("risks", ""), owner=area.get("owner", area.get("roleLabel", "")),
            area=area_id, gate=gate or "—", role=area.get("role", ""),
            role_label=area.get("roleLabel", ""), plan_id=plan_id)
        out.append({
            "id": f"plan-{area_id}",
            "title": f"{area_id} · {area['title']}",
            "body": body,
            "labels": ["plan", f"area:{area_id}", f"role:{area.get('role', '')}"]
                      + ([f"gate:{gate}"] if gate else []),
            "area": area_id,
            "gate": gate,
            "role": area.get("role", ""),
            "role_label": area.get("roleLabel", ""),
            "evidence": area.get("evidence", ""),
            "requirement": area.get("requirement", ""),
        })

    if include_unknowns:
        for item in plan.get("unknowns", [])[:10]:
            out.append({
                "id": f"plan-q-{item.get('id', '')}",
                "title": f"Answer before G0: {item['question']}",
                "body": ("### The question\n" + item["question"] +
                         "\n\n### How to close it\n" + item.get("how_to_resolve", "") +
                         f"\n\n> Framework question `{item.get('id', '')}` · plan {plan_id}\n"),
                "labels": ["plan", "question", "gate:G0"],
                "area": "", "gate": "G0", "role": "", "role_label": "",
                "evidence": "", "requirement": item["question"],
            })
    return out


def render_json(items: List[dict]) -> str:
    return json.dumps(items, indent=2, ensure_ascii=False)


def _cell(value: str) -> str:
    """A spreadsheet is a program: a cell starting with = + - @ is executed on open.

    The catalogue's own tests check for this; an export that other people import needs the same care.
    """
    text = str(value if value is not None else "")
    return "'" + text if text[:1] in ("=", "+", "-", "@", "\t", "\r") else text


def render_csv(items: List[dict]) -> str:
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["title", "body", "labels", "area", "gate", "role", "role_label"])
    for item in items:
        writer.writerow([_cell(item["title"]), _cell(item["body"]), _cell(";".join(item["labels"])),
                         _cell(item["area"]), _cell(item["gate"]), _cell(item["role"]),
                         _cell(item["role_label"])])
    return buffer.getvalue()


def render_markdown(items: List[dict], plan: Optional[dict] = None) -> str:
    idea = (plan or {}).get("idea", "")
    lines = [f"# Build backlog — {idea}" if idea else "# Build backlog", "",
             f"{len(items)} issues, one per area the framework put in scope. Each carries the evidence "
             f"that closes it; an issue is done when that evidence exists, not when the work feels done.", ""]
    by_gate: Dict[str, List[dict]] = {}
    for item in items:
        by_gate.setdefault(item["gate"] or "no gate", []).append(item)
    for gate in sorted(by_gate, key=lambda name: (name == "no gate", name)):
        lines += [f"## {gate}", ""]
        for item in by_gate[gate]:
            lines.append(f"- [ ] **{item['title']}** — {item['role_label'] or 'unowned'}")
            if item.get("evidence"):
                lines.append(f"      evidence: {item['evidence'][:180]}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"
