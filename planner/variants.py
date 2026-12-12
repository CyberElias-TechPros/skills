"""What would change if you answered differently.

The engine is deterministic, so this is not a forecast — it is the same plan computed under another
answer set, diffed against the one you have. That makes it the cheapest useful thing in the product:
a founder can see that a home-market, thousands-scale launch drops five areas and two unknowns
*before* spending a version or a credit on finding out.

No model is involved. The output says what moves, never what it will cost.
"""
from __future__ import annotations

from typing import Dict, List


def _states(plan: dict) -> Dict[str, str]:
    return plan.get("area_states", {})


def _gate_open_rows(plan: dict) -> Dict[str, List[str]]:
    """Gate id → the evidence rows that apply, so a variant can say which gate got heavier."""
    out: Dict[str, List[str]] = {}
    for gate in plan.get("gates", []):
        rows = [row["required"] for row in gate.get("rows", [])
                if str(row.get("status", "")).startswith("in scope")]
        out[gate["id"]] = rows
    return out


def compare(base: dict, variant: dict, areas: Dict[str, dict], name: str = "variant") -> dict:
    base_states, variant_states = _states(base), _states(variant)
    entering = [area for area, state in variant_states.items()
                if state == "required" and base_states.get(area) != "required"]
    leaving = [area for area, state in base_states.items()
               if state == "required" and variant_states.get(area) != "required"]
    deferred_changed = {area: variant_states[area] for area in variant_states
                        if variant_states[area] == "deferred" and base_states.get(area) != "deferred"}

    base_unknowns = {item["question"] for item in base.get("unknowns", [])}
    variant_unknowns = {item["question"] for item in variant.get("unknowns", [])}
    roles_base = {role["id"]: role for role in base.get("roles", [])}
    roles_variant = {role["id"]: role for role in variant.get("roles", [])}

    gates_base, gates_variant = _gate_open_rows(base), _gate_open_rows(variant)
    heavier = {gate: [row for row in gates_variant.get(gate, []) if row not in gates_base.get(gate, [])]
               for gate in gates_variant}
    lighter = {gate: [row for row in gates_base.get(gate, []) if row not in gates_variant.get(gate, [])]
               for gate in gates_base}

    return {
        "name": name,
        "answers": variant.get("answers", {}),
        "counts": variant.get("counts", {}),
        "counts_delta": {key: variant.get("counts", {}).get(key, 0) - base.get("counts", {}).get(key, 0)
                         for key in ("required", "conditional", "deferred", "roles")},
        "profile": {axis: value["tier"] for axis, value in (variant.get("profile") or {}).items()
                    if isinstance(value, dict)},
        "profile_changes": {
            axis: [value["tier"], variant["profile"][axis]["tier"]]
            for axis, value in (base.get("profile") or {}).items()
            if isinstance(value, dict) and isinstance((variant.get("profile") or {}).get(axis), dict)
            and value["tier"] != (variant.get("profile") or {})[axis]["tier"]},
        "entering": [{"area": area, "title": areas.get(area, {}).get("title", ""),
                      "state": variant_states[area]} for area in sorted(entering)],
        "leaving": [{"area": area, "title": areas.get(area, {}).get("title", ""),
                     "state": variant_states.get(area, "out of scope")} for area in sorted(leaving)],
        "deferred": [{"area": area, "title": areas.get(area, {}).get("title", "")}
                     for area in sorted(deferred_changed)],
        "unknowns_resolved": sorted(base_unknowns - variant_unknowns)[:12],
        "unknowns_opened": sorted(variant_unknowns - base_unknowns)[:12],
        "roles_added": [roles_variant[role]["role"] for role in roles_variant if role not in roles_base],
        "roles_removed": [roles_base[role]["role"] for role in roles_base if role not in roles_variant],
        "gates_heavier": {gate: rows for gate, rows in heavier.items() if rows},
        "gates_lighter": {gate: rows for gate, rows in lighter.items() if rows},
        "identical": not (entering or leaving or deferred_changed
                          or base.get("profile") != variant.get("profile")
                          or base_unknowns ^ variant_unknowns
                          or set(roles_base) ^ set(roles_variant)),
    }


def render_markdown(deltas: List[dict], base_label: str = "the plan") -> str:
    lines = [f"# What would change — against {base_label}", "",
             "The same deterministic engine, run on different answers. No model, no estimate: "
             "what moves is what the framework would oblige.", ""]
    for delta in deltas:
        lines += [f"## {delta['name']}", ""]
        if delta["identical"]:
            lines += ["No change: those answers do not move this plan.", ""]
            continue
        if delta["answers"]:
            lines.append("Answers: " + ", ".join(f"{key}={value}" for key, value in delta["answers"].items()))
        counts = delta["counts_delta"]
        lines += [f"Scope: {delta['counts'].get('required', 0)} required "
                  f"({counts.get('required', 0):+d}), {delta['counts'].get('conditional', 0)} conditional "
                  f"({counts.get('conditional', 0):+d}), {delta['counts'].get('deferred', 0)} deferred "
                  f"({counts.get('deferred', 0):+d})", ""]
        if delta["entering"]:
            lines.append("**Enters scope:** " + "; ".join(f"{i['area']} {i['title']}" for i in delta["entering"][:10]))
        if delta["leaving"]:
            lines.append("**Leaves scope:** " + "; ".join(f"{i['area']} {i['title']}" for i in delta["leaving"][:10]))
        if delta["deferred"]:
            lines.append("**Deferred:** " + ", ".join(item["area"] for item in delta["deferred"][:10]))
        if delta["unknowns_resolved"]:
            lines.append(f"**Answers {len(delta['unknowns_resolved'])} question(s):** "
                         + "; ".join(delta["unknowns_resolved"][:3]))
        if delta["roles_added"] or delta["roles_removed"]:
            lines.append("**Roles:** " + ", ".join([f"+{r}" for r in delta["roles_added"]]
                                                   + [f"−{r}" for r in delta["roles_removed"]]))
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"
