"""What changed between two plans, and why that matters.

Plans are deterministic, so two plan files can be compared exactly. That is the property that makes
them reviewable: a tier that moved is a decision that changed, not a model's mood.
"""
from __future__ import annotations

from typing import Dict, List

STATE_ORDER = ("required", "conditional", "deferred")


def diff(old: dict, new: dict, old_label: str = "earlier", new_label: str = "later") -> dict:
    old_states = old.get("area_states", {})
    new_states = new.get("area_states", {})
    moved: Dict[str, Dict[str, str]] = {}
    for area_id in sorted(set(old_states) | set(new_states)):
        before, after = old_states.get(area_id), new_states.get(area_id)
        if before != after:
            moved[area_id] = {"from": before or "absent", "to": after or "absent"}

    entered = [a for a, move in moved.items() if move["to"] == "required" and move["from"] != "required"]
    left = [a for a, move in moved.items() if move["from"] == "required" and move["to"] != "required"]
    conditional = [a for a, move in moved.items()
                   if "conditional" in (move["from"], move["to"]) and a not in entered and a not in left]

    old_unknowns = {u["id"] for u in old.get("unknowns", [])}
    new_unknowns = {u["id"] for u in new.get("unknowns", [])}
    questions = {q["id"]: q["text"] for q in new.get("questions", []) or old.get("questions", [])}

    old_roles = {role["id"]: role for role in old.get("roles", [])}
    new_roles = {role["id"]: role for role in new.get("roles", [])}
    role_moves = []
    for role_id in sorted(set(old_roles) | set(new_roles)):
        before = old_roles.get(role_id, {}).get("share", 0)
        after = new_roles.get(role_id, {}).get("share", 0)
        if before != after:
            role_moves.append({"id": role_id, "role": (new_roles.get(role_id) or old_roles.get(role_id))["role"],
                               "from": before, "to": after})

    tier_moves = []
    for axis in ("complexity", "assurance", "purpose"):
        before = old.get("profile", {}).get(axis, {}).get("tier")
        after = new.get("profile", {}).get(axis, {}).get("tier")
        if before != after:
            tier_moves.append({"axis": axis, "from": before, "to": after,
                               "why": new.get("profile", {}).get(axis, {}).get("reasons", [])})

    old_gates = {f"{gate['id']}/{row['required']}" for gate in old.get("gates", []) for row in gate["rows"]}
    new_gates = {f"{gate['id']}/{row['required']}" for gate in new.get("gates", []) for row in gate["rows"]}

    return {
        "ideas": {"old": old.get("idea", ""), "new": new.get("idea", "")},
        "labels": {"old": old_label, "new": new_label},
        "identical": old == new,
        "archetype": {"old": old.get("archetype", {}).get("name", ""),
                      "new": new.get("archetype", {}).get("name", "")},
        "tiers": tier_moves,
        "counts": {"old": old.get("counts", {}), "new": new.get("counts", {})},
        "scope": {"entered": entered, "left": left, "conditional_moved": conditional, "all_moves": moved},
        "focus": {"added": sorted(set(new.get("focus", [])) - set(old.get("focus", []))),
                  "removed": sorted(set(old.get("focus", [])) - set(new.get("focus", [])))},
        "questions": {"resolved": sorted(old_unknowns - new_unknowns, key=lambda q: list(questions).index(q)
                                         if q in questions else 99),
                      "opened": sorted(new_unknowns - old_unknowns, key=lambda q: list(questions).index(q)
                                       if q in questions else 99),
                      "text": questions},
        "roles": role_moves,
        "gates": {"added": sorted(new_gates - old_gates), "removed": sorted(old_gates - new_gates)},
    }


def _names(area_map: Dict[str, dict], ids: List[str], limit: int = 40) -> str:
    parts = [f"`{area_id}` {area_map.get(area_id, {}).get('title', '')}".strip() for area_id in ids[:limit]]
    if len(ids) > limit:
        parts.append(f"and {len(ids) - limit} more")
    return ", ".join(parts)


def render_diff(result: dict, area_map: Dict[str, dict]) -> str:
    lines = ["# What changed in the plan", ""]
    old_label, new_label = result["labels"]["old"], result["labels"]["new"]
    if result["ideas"]["old"] != result["ideas"]["new"]:
        lines += [f"*Two different ideas are being compared: “{result['ideas']['old']}” ({old_label}) and "
                  f"“{result['ideas']['new']}” ({new_label}). Differences below reflect both the wording "
                  f"and the answers.*", ""]
    else:
        lines += [f"*Same idea, {old_label} → {new_label}. Everything below is the effect of the answers.*", ""]

    if result["identical"]:
        return "\n".join(lines + ["Nothing changed: the two plans are byte-for-byte identical, which is what "
                                  "determinism buys you.", ""])

    lines += ["## Shape", ""]
    if result["archetype"]["old"] != result["archetype"]["new"]:
        lines.append(f"- Archetype: **{result['archetype']['old'] or 'none'}** → "
                     f"**{result['archetype']['new'] or 'none'}**")
    else:
        lines.append(f"- Archetype unchanged: {result['archetype']['new'] or 'none'}")
    for move in result["tiers"]:
        why = "; ".join(move["why"]) if move["why"] else "no floor triggered"
        lines.append(f"- {move['axis'].title()}: **{move['from']} → {move['to']}** ({why})")
    old_counts, new_counts = result["counts"]["old"], result["counts"]["new"]
    for key in ("required", "conditional", "deferred"):
        if old_counts.get(key) != new_counts.get(key):
            lines.append(f"- {key.title()} areas: {old_counts.get(key)} → {new_counts.get(key)}")
    lines.append("")

    if result["scope"]["entered"]:
        lines += [f"## Came into scope ({len(result['scope']['entered'])})", "",
                  _names(area_map, result["scope"]["entered"]), ""]
    if result["scope"]["left"]:
        lines += [f"## Left scope ({len(result['scope']['left'])})", "",
                  _names(area_map, result["scope"]["left"]), ""]
    if result["scope"]["conditional_moved"]:
        lines += [f"## Moved between conditional and deferred ({len(result['scope']['conditional_moved'])})", ""]
        for area_id in result["scope"]["conditional_moved"]:
            move = result["scope"]["all_moves"][area_id]
            lines.append(f"- `{area_id}` {area_map.get(area_id, {}).get('title', '')}: "
                         f"{move['from']} → {move['to']}")
        lines.append("")

    if result["focus"]["added"] or result["focus"]["removed"]:
        lines += ["## Focus", ""]
        if result["focus"]["added"]:
            lines.append(f"- Now carries the product: {_names(area_map, result['focus']['added'])}")
        if result["focus"]["removed"]:
            lines.append(f"- No longer carries the product: {_names(area_map, result['focus']['removed'])}")
        lines.append("")

    if result["questions"]["resolved"] or result["questions"]["opened"]:
        lines += ["## Questions", ""]
        for qid in result["questions"]["resolved"]:
            lines.append(f"- **Resolved:** {result['questions']['text'].get(qid, qid)}")
        for qid in result["questions"]["opened"]:
            lines.append(f"- **Now open:** {result['questions']['text'].get(qid, qid)}")
        lines.append("")

    if result["roles"]:
        lines += ["## Ownership", ""]
        for move in result["roles"][:15]:
            arrow = "↑" if move["to"] > move["from"] else "↓"
            lines.append(f"- {move['role']}: {move['from']}% → {move['to']}% {arrow}")
        lines.append("")

    if result["gates"]["added"] or result["gates"]["removed"]:
        lines += ["## Gates", ""]
        if result["gates"]["added"]:
            lines.append(f"- Evidence now required: {', '.join(result['gates']['added'])}")
        if result["gates"]["removed"]:
            lines.append(f"- Evidence no longer required: {', '.join(result['gates']['removed'])}")
        lines.append("")

    if not any([result["tiers"], result["scope"]["all_moves"], result["questions"]["resolved"],
                result["questions"]["opened"], result["roles"], result["gates"]["added"], result["gates"]["removed"]]):
        lines += ["The structure is unchanged; the two plans differ only in wording or ordering.", ""]
    return "\n".join(lines)
