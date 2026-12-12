"""Render a plan as a document a person can work from.

Markdown, because every artefact in this repository ends up in a repository, and because a plan
that cannot be diffed cannot be reviewed.
"""
from __future__ import annotations

from datetime import date as date_type
from typing import Dict, List


def _table(headers: List[str], rows: List[List[str]]) -> str:
    out = ["| " + " | ".join(headers) + " |", "|" + "|".join(["---"] * len(headers)) + "|"]
    for row in rows:
        out.append("| " + " | ".join(cell.replace("|", "\\|") for cell in row) + " |")
    return "\n".join(out)


def _cells(text: str, limit: int = 240) -> str:
    text = " ".join((text or "").split())
    return text if len(text) <= limit else text[: limit - 1].rstrip() + "…"


def render(plan: dict, areas_by_id: Dict[str, dict], today: str | None = None) -> str:
    today = today or date_type.today().isoformat()
    number = iter(range(1, 20))

    def heading(title: str) -> str:
        return f"## {next(number)} · {title}"
    archetype = plan["archetype"]
    profile = plan["profile"]
    counts = plan["counts"]
    lines: List[str] = []

    title = plan["idea"][:90] + ("…" if len(plan["idea"]) > 90 else "")
    lines += [f"# App plan — {title}", ""]

    confirmed = len([key for key in plan["answers"] if plan["answers"][key] and key not in plan["inferred"]])
    n = len(plan["inferred"])
    sources = f"the idea text, {n} assumption{'' if n == 1 else 's'} read from that wording"
    if confirmed:
        sources += f", {confirmed} answers you confirmed"
    lines += [f"*Generated {today} from {sources}. Nothing here was fetched from the internet: the "
              f"areas, gates and rules come from the planning system in this repository, and the "
              f"repositories named come from a catalogue verified {plan['coverage']['verified']}.*", ""]

    # 1 ─ archetype
    lines += [heading("What this looks like"), ""]
    if archetype["name"]:
        lines += [f"**Nearest archetype:** {archetype['name']} · *{archetype['family']}*", "",
                  f"> {archetype['definition']}", "",
                  f"*Confidence: {archetype['confidence']['level']}.* {archetype['confidence']['note']}", "",
                  f"**The classic failure of this shape:** {archetype['classic_failure']}.", ""]
        if archetype["candidates"][1:]:
            lines += [_table(["Other candidates", "Score", "Matched on"],
                             [[c["name"], str(c["score"]), ", ".join(c["matched"][:6])]
                              for c in archetype["candidates"][1:]]), ""]
    else:
        lines += ["No archetype matched the wording. The profile below is a default: answer the "
                  "questions in “What I do not know” and the plan sharpens.", ""]

    # 2 ─ profile
    lines += [heading("How demanding it is"), "",
              f"**Working profile: `{profile['card']}`** — complexity · assurance · purpose depth.", ""]
    rows = []
    names = {"complexity": "Complexity", "assurance": "Assurance", "purpose": "Purpose depth"}
    for key in ("complexity", "assurance", "purpose"):
        axis = profile[key]
        rows.append([names[key], f"**{axis['tier']}**", "; ".join(axis["reasons"]),
                     axis.get("archetype_tier") or "—"])
    lines += [_table(["Axis", "Tier", "Why", "Archetype's typical tier"], rows), ""]
    for key in ("complexity", "assurance", "purpose"):
        note = profile[key].get("note")
        if note:
            lines += [f"- {note}"]
    if any(profile[key].get("note") for key in ("complexity", "assurance", "purpose")):
        lines += [""]

    # 3 ─ assumptions
    if plan["inferred"]:
        lines += [heading("What I assumed from your wording"), "",
                  "Each of these changed the plan. Correct one and the plan changes with it.", ""]
        rows = []
        for question in plan["questions"]:
            qid = question["id"]
            if qid not in plan["inferred"]:
                continue
            info = plan["inferred"][qid]
            label = next((o["label"] for o in question["options"] if o["value"] == info["value"]), info["value"])
            rows.append([_cells(question["text"], 70), f"**{label}**", f"“{info['evidence']}”"])
        lines += [_table(["Question", "Assumed answer", "Because the idea says"], rows), ""]

    # 4 ─ scope
    lines += [heading("What applies"), "",
              f"**{counts['required']} areas required · {counts['conditional']} conditional · "
              f"{counts['deferred']} deferred** of {len(areas_by_id)}.", "",
              "A required area is not a task to complete; it is a question the plan must be able to "
              "answer with evidence before the gate that needs it. Rows marked *brief is fine* need a "
              "short written answer at this complexity, not a workstream — the flag lowers the depth, "
              "never the obligation to have an answer.", ""]
    by_layer: Dict[int, List[str]] = {}
    for area_id in plan["required"]:
        by_layer.setdefault(areas_by_id[area_id]["layer"], []).append(area_id)
    for layer in sorted(by_layer):
        name = areas_by_id[by_layer[layer][0]]["layerName"]
        lines += [f"### Layer {layer} — {name}", ""]
        rows = []
        for area_id in by_layer[layer]:
            area = areas_by_id[area_id]
            flags = []
            if area_id in plan["focus"]:
                flags.append("**carries the product**")
            if area_id in plan["light"]:
                flags.append("brief is fine")
            why = "; ".join(plan["reasons"].get(area_id, [])) or "universal spine"
            rows.append([f"**{area_id}**", _cells(area["title"], 44), _cells(why, 120),
                         _cells(area.get("requirement", ""), 160),
                         _cells(area.get("evidence", ""), 150), area.get("roleLabel", "")])
        lines += [_table(["ID", "Area", "Why it applies", "What it must do",
                          "Evidence required", "Accountable"], rows), ""]

    # 5 ─ conditional
    if plan["conditional"]:
        lines += [heading("Conditional — these fire only if something is true"), ""]
        rows = []
        for area_id, why in plan["conditional"].items():
            area = areas_by_id.get(area_id, {})
            rows.append([f"**{area_id}**", _cells(area.get("title", ""), 50), _cells("; ".join(why), 170)])
        lines += [_table(["ID", "Area", "Fires when"], rows), ""]
        lines += ["Unanswered questions are why this section is as long as it is. Every row here is a "
                  "risk you are carrying silently until the question is answered, or a scope you have "
                  "decided to leave out — but decided, not defaulted.", ""]

    # 6 ─ deferred
    if plan["deferred"]:
        lines += [heading("Deferred — out of scope, and what would bring each one back"), ""]
        rows = []
        for area_id in plan["deferred"]:
            trigger = plan["deferred_triggers"].get(area_id, "a decision you have already made")
            rows.append([f"`{area_id}`", areas_by_id[area_id]["title"], _cells(trigger, 160)])
        lines += [_table(["ID", "Area", "Would come back if"], rows), "",
                  "Deferred is a decision, not an omission: if a gate review or a customer makes one of "
                  "these true, move it into scope and re-plan.", ""]

    # 7 ─ gates
    lines += [heading("Gates — what must exist before each decision"), ""]
    for gate in plan["gates"]:
        lines += [f"### {gate['id']} · {gate['title']}", "", f"*{gate['question']}*", ""]
        rows = []
        for row in gate["rows"]:
            listed_pending = ", ".join(row["blocked_by"])
            if row["applies_to"] and row["blocked_by"]:
                areas = f"{', '.join(row['applies_to'])} · plus {listed_pending}"
            elif row["applies_to"]:
                areas = ", ".join(row["applies_to"])
            else:
                areas = "—"
            rows.append([row["required"], _cells(row["evidence"], 190), areas, row["status"]])
        lines += [_table(["Required", "Evidence", "Your areas", "Where you stand"], rows), ""]

    # 8 ─ roles
    lines += [heading("Who owns it"), "",
              f"The plan's areas map onto {len(plan['roles'])} of the 53 roles. The share column is the "
              "proportion of required areas that role is accountable for — a load warning, not a headcount.", ""]
    lines += [_table(["Role", "ID", "Areas accountable", "Share"],
                     [[r["role"], r["id"], str(r["areas"]), f"{r['share']}%"] for r in plan["roles"][:15]]),
              ""]
    coverage = plan["coverage"]
    lines += ["### Capability coverage", "",
              f"Repositories open each domain; every row was verified on {coverage['verified']}.", ""]
    rows = []
    for domain in coverage["domains"]:
        opener = "<br>".join(f"[{o['name']}]({o['url']})" for o in domain["opener"]) or "—"
        state = "covered" if domain["covered"] else "**nobody**"
        rows.append([domain["domain"], f"`{domain['code']}`", state, opener])
    lines += [_table(["Domain", "Pack", "Role coverage", "Opener"], rows), ""]
    if coverage["gaps"]:
        lines += [f"**Gaps:** {', '.join(coverage['gaps'])}. Nobody in this plan is accountable for "
                  "these domains. Either engage a role, accept the risk in writing, or cut the scope "
                  "that assumes it.", ""]

    # 9 ─ risks
    lines += [heading("Risks this plan has to answer"), ""]
    lines += [_table(["Where", "The risk"], [[r["area"], _cells(r["risk"], 220)] for r in plan["risks"]]), ""]

    # 10 ─ unknowns
    lines += [heading("What I do not know"), "",
              "Unanswered questions, in the order they change the plan most. Answering one moves "
              "conditional areas into or out of scope.", ""]
    lines += [_table(["Question", "How to close it"],
                      [[_cells(u["question"], 90), _cells(u["how_to_resolve"], 200)] for u in plan["unknowns"]]),
              ""]

    # 11 ─ actions
    lines += [heading("First actions, in order"), ""]
    for index, action in enumerate(plan["actions"], 1):
        lines += [f"{index}. **{action['area']} {action['title']}** — {_cells(action['action'], 200)}",
                  f"   *{action['gate']} · owner {action['owner'] or 'unassigned'} · evidence: {_cells(action['evidence'], 140)}*"]
    lines += [""]

    lines += ["---", "",
              "## Method and limits", "",
              "- Areas, gates and weights are read from `app-planning/MASTER.md`, `GATES.md`, "
              "`ASSESSMENT.md` and `PROFILING.md`. The trigger rules are `planner/spec/rules.json`; "
              "you can diff them against the source documents.",
              "- The archetype and every assumed answer are labelled. The planner never states a market "
              "fact, a competitor, a price or a user count — it has no data for those.",
              "- Tier ratings are planning postures, not predictions. The assurance tier is the one that "
              "is expensive to under-shoot.",
              "- This is engineering and product guidance. It is not legal, financial or tax advice. "
              "GDPR and the Nigeria Data Protection Act 2023 are named where they apply, but a lawyer "
              "decides what binds you.",
              ""]
    return "\n".join(lines)


def summary(plan: dict) -> str:
    """One screen: what the plan is and what it implies."""
    profile = plan["profile"]
    return "\n".join([
        f"Archetype: {plan['archetype']['name'] or 'unknown'} ({plan['archetype']['confidence']['level']})",
        f"Profile:   {profile['card']}",
        f"Scope:     {plan['counts']['required']} required, {plan['counts']['conditional']} conditional, "
        f"{plan['counts']['deferred']} deferred",
        f"Roles:     {plan['counts']['roles']} implied; gaps: {', '.join(plan['coverage']['gaps']) or 'none'}",
        f"Unknowns:  {len(plan['unknowns'])}",
    ])
