"""Compose a full app plan: the framework decides what matters, a model writes it out.

The engine in `engine.py` is deliberately deterministic — it decides which of the 72 areas apply and
what evidence each needs. This module turns that into the document a founder actually reads: use
cases, scenarios, flows, business model, UI/UX, domain logic, data model, system shape, risks,
delivery and metrics.

Two rules keep it honest:

* **Grounding.** The prompt carries the plan — archetype, tiers, the areas in scope with their
  requirements, the gates, the open questions — and every generated item must cite area ids from it.
* **No pretending.** With no model configured, the composer writes a *framework draft*: a complete
  worksheet built from the same plan, labelled as such. It never fabricates model output, and a
  failed model call degrades to the draft with the reason recorded.
"""
from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from typing import Callable, Dict, List, Optional, Tuple

from planner.ai import Model, ModelError, sectioned

SECTIONS = ["summary", "use_cases", "scenarios", "flows", "business", "ux",
            "logic", "data", "system", "risks", "delivery", "metrics"]

MINIMUMS = {"use_cases": 3, "scenarios": 4, "flows": 2, "risks": 4,
            "screens": 3, "milestones": 4, "rules": 3, "entities": 3}

SYSTEM_PROMPT = """You are a principal product architect writing the plan for an app that someone is
about to build. You are concrete, specific to this product, and quiet: no marketing voice, no
superlatives, no invented statistics, no invented competitor names, no invented market sizes.

Hard rules:
1. Every item you write must cite one or more area ids from the plan you are given (for example "P4",
   "T3", "R2"). Never invent an id.
2. Anything you cannot know must be written as an assumption to verify, in the form
   "[assumption] <what to check and how>". Never present a guess as a fact.
3. Write for this idea. A marketplace, a clinic system and a CLI need different use cases, flows and
   screens. Generic advice is a failure.
4. Failure paths matter as much as happy paths: timeouts, abuse, partial writes, offline, permission
   errors, and what the user sees.
5. Accessibility and privacy are design constraints, not sections to bolt on.
6. Return only a JSON object matching the requested schema. No prose before or after it."""


def _is_empty(value: object) -> bool:
    """A validated section is a scaffold with empty strings where the model wrote nothing.
    Truthiness is not the test: {"model": "", "pricing_metric": ""} is an empty section."""
    if value is None:
        return True
    if isinstance(value, str):
        return not value.strip()
    if isinstance(value, (list, tuple)):
        return all(_is_empty(item) for item in value)
    if isinstance(value, dict):
        return all(_is_empty(item) for item in value.values())
    return False


def _money_or_number(text: str) -> bool:
    return bool(re.search(r"(?:[$£€₦]\s?\d|\b\d+\s?%|\b\d{2,}\b)", text or ""))


def grounding(plan: dict, areas: Dict[str, dict], budget: int = 7000) -> str:
    """A compact, complete view of the plan for the prompt, trimmed to a character budget."""
    lines = [f"IDEA: {plan['idea']}",
             f"ARCHETYPE: {plan['archetype']['name'] or 'unclassified'} "
             f"({plan['archetype']['family'] or 'no family'})",
             f"PROFILE: {plan['profile']['card']} (complexity · assurance · purpose depth)",
             f"CLASSIC FAILURE OF THIS SHAPE: {plan['archetype']['classic_failure'] or 'unknown'}",
             "", "AREAS IN SCOPE (id · title · what it must do · evidence that closes it):"]
    for area_id in plan["required"]:
        area = areas[area_id]
        line = (f"- {area_id} · {area['title']} · {area['requirement'][:190]} "
                f"· evidence: {area['evidence'][:150]}")
        if len("\n".join(lines)) + len(line) > budget:
            lines.append(f"- … {len(plan['required']) - plan['required'].index(area_id)} more areas apply "
                         f"(use only ids you were shown)")
            break
        lines.append(line)

    conditional = [f"{area_id} ({areas[area_id]['title']})" for area_id in list(plan["conditional"])[:10]]
    if conditional:
        lines += ["", "CONDITIONAL AREAS (cite only if the idea clearly triggers them): " + "; ".join(conditional)]

    lines += ["", "GATES (evidence the plan must eventually produce):"]
    for gate in plan["gates"]:
        rows = "; ".join(f"{row['required']}: {row['evidence'][:90]}" for row in gate["rows"][:4])
        lines.append(f"- {gate['id']} {gate['title']} — {rows}")

    unknowns = [u["question"] for u in plan["unknowns"]][:12]
    if unknowns:
        lines += ["", "UNANSWERED (write around them; do not invent answers): " + " | ".join(unknowns)]

    if plan.get("coverage", {}).get("gaps"):
        lines += ["", "NOBODY IS ACCOUNTABLE YET FOR: " + ", ".join(plan["coverage"]["gaps"])]

    roles = ", ".join(f"{role['role']} ({role['areas']})" for role in plan["roles"][:10])
    if roles:
        lines += ["", "ACCOUNTABLE ROLES: " + roles]

    risks = "; ".join(r["risk"][:110] for r in plan["risks"][:6])
    if risks:
        lines += ["", "KNOWN FAILURE MODES: " + risks]
    return "\n".join(lines)


SCHEMA_GUIDE = """Return ONE JSON object with exactly these keys.

summary: {title, one_liner, audience, problem, solution, success_metric, areas[],
          out_of_scope[], risks[]}
use_cases: [ {name, actor, goal, preconditions[], steps[], alternatives[], postconditions[], areas[]} ]
scenarios: [ {name, kind: "happy"|"failure"|"abuse"|"edge", narrative, expected, areas[]} ]
flows: [ {name, trigger, steps: [{step, system, state}], states[], errors[], areas[]} ]
business: {model, pricing_metric, packaging[], unit_economics: [{line, assumption, how_to_verify}],
           gtm[], competition_questions[], areas[]}
ux: {principles[], navigation, screens: [{name, purpose, states[], areas[]}], accessibility[]}
logic: {rules: [{rule, why, error, areas[]}], permissions: [{role, can, cannot}],
        state_machines[], edge_cases[]}
data: {entities: [{name, fields[], pii: "none"|"personal"|"sensitive", retention}],
       lifecycle[], deletion, areas[]}
system: {architecture[], services[], integrations[], nfr: [{metric, target, why}], areas[]}
risks: [ {risk, trigger, mitigation, owner_role, areas[]} ]
delivery: {milestones: [{name, gate: "G0".."G7", exit_criteria[], long_lead: true|false}],
           critical_path[], team[]}
metrics: {north_star, guardrails[], events[]}

Write 4–8 use cases, 5–8 scenarios (at least two failure or abuse), 2–4 flows with real state names,
5–10 screens, 4–8 rules, 4–8 entities, 4–8 risks, 4–8 milestones. Every areas[] list holds ids from
the plan. Keep every string under 300 characters unless it is a narrative, and those under 900."""


def build_prompt(idea: str, plan: dict, areas: Dict[str, dict], extra_notes: str = "") -> str:
    parts = [
        "PLAN CONTEXT (produced by the planning framework; treat it as the truth about scope):",
        grounding(plan, areas),
        "",
        "SCHEMA:",
        SCHEMA_GUIDE,
    ]
    if plan.get("inferred"):
        assumed = "; ".join(f"{qid}={info['value']}" for qid, info in plan["inferred"].items())
        parts += ["", f"ASSUMED FROM THE USER'S WORDING (write around them): {assumed}"]
    if extra_notes.strip():
        parts += ["", "THE USER ADDED:", extra_notes.strip()[:2000]]
    parts += ["", f"IDEA, verbatim: {idea}", "", "Write the JSON object now."]
    return "\n".join(parts)


# --------------------------------------------------------------------- validation

def _text(value, limit: int = 900) -> str:
    if value is None:
        return ""
    if isinstance(value, (int, float)):
        value = str(value)
    if not isinstance(value, str):
        return ""
    return " ".join(value.split())[:limit]


def _items(value, limit: int = 12) -> List:
    return value[:limit] if isinstance(value, list) else []


def _strings(value, limit: int = 12, length: int = 300) -> List[str]:
    return [_text(item, length) for item in _items(value, limit) if _text(item, length)]


def _area_ids(value, known: set) -> List[str]:
    ids = []
    for item in _items(value, 8):
        text = str(item).strip()
        if text in known and text not in ids:
            ids.append(text)
    return ids


def _fallback_area(plan: dict, hint: List[str]) -> List[str]:
    for area_id in hint:
        if area_id in plan["area_states"] and plan["area_states"][area_id] in ("required", "conditional"):
            return [area_id]
    return []


def validate(raw: dict, plan: dict) -> Tuple[dict, List[str]]:
    """Keep what is well-formed, drop what is not, and say exactly what was dropped."""
    known = set(plan["area_states"])
    warnings: List[str] = []
    out: Dict[str, object] = {}

    if not isinstance(raw, dict):
        return {}, ["the model did not return a JSON object"]

    summary = raw.get("summary") if isinstance(raw.get("summary"), dict) else {}
    out["summary"] = {
        "title": _text(summary.get("title"), 120) or plan["idea"][:110],
        "one_liner": _text(summary.get("one_liner"), 300) or plan["idea"],
        "audience": _text(summary.get("audience"), 300),
        "problem": _text(summary.get("problem"), 600),
        "solution": _text(summary.get("solution"), 600),
        "success_metric": _text(summary.get("success_metric"), 300),
        "areas": _area_ids(summary.get("areas"), known) or _fallback_area(plan, ["S1", "S8"]),
        "out_of_scope": _strings(summary.get("out_of_scope"), 8),
        "risks": _strings(summary.get("risks"), 6),
    }

    def one(item, keys, area_hint):
        if not isinstance(item, dict):
            return None
        record = {key: _text(item.get(key)) if key not in
                  ("preconditions", "steps", "alternatives", "postconditions", "states", "errors",
                   "fields", "areas", "exit_criteria", "can", "cannot") else _strings(item.get(key))
                  for key in keys}
        record["areas"] = _area_ids(item.get("areas"), known) or _fallback_area(plan, area_hint)
        return record

    use_cases = [one(item, ["name", "actor", "goal", "preconditions", "steps",
                            "alternatives", "postconditions"], ["P2", "P4"])
                 for item in _items(raw.get("use_cases"))]
    use_cases = [item for item in use_cases if item and item["name"] and item["goal"]]
    out["use_cases"] = use_cases

    scenarios = []
    for item in _items(raw.get("scenarios")):
        record = one(item, ["name", "narrative", "expected"], ["R6", "T8"])
        if not record or not record["name"]:
            continue
        kind = _text(item.get("kind"), 20).lower()
        record["kind"] = kind if kind in ("happy", "failure", "abuse", "edge") else "happy"
        scenarios.append(record)
    out["scenarios"] = scenarios

    flows = []
    for item in _items(raw.get("flows")):
        if not isinstance(item, dict) or not _text(item.get("name")):
            continue
        steps = []
        for step in _items(item.get("steps"), 14):
            if isinstance(step, dict):
                steps.append({"step": _text(step.get("step"), 300), "system": _text(step.get("system"), 200),
                              "state": _text(step.get("state"), 60)})
            elif isinstance(step, str) and step.strip():
                steps.append({"step": _text(step), "system": "", "state": ""})
        flows.append({"name": _text(item.get("name"), 120), "trigger": _text(item.get("trigger"), 300),
                      "steps": [s for s in steps if s["step"]], "states": _strings(item.get("states"), 10, 60),
                      "errors": _strings(item.get("errors"), 10),
                      "areas": _area_ids(item.get("areas"), known) or _fallback_area(plan, ["P2", "P7"])})
    out["flows"] = flows

    business = raw.get("business") if isinstance(raw.get("business"), dict) else {}
    out["business"] = {
        "model": _text(business.get("model"), 600),
        "pricing_metric": _text(business.get("pricing_metric"), 300),
        "packaging": _strings(business.get("packaging"), 8),
        "unit_economics": [
            {"line": _text(item.get("line"), 200), "assumption": _text(item.get("assumption"), 400),
             "how_to_verify": _text(item.get("how_to_verify"), 300)}
            for item in _items(business.get("unit_economics"), 8) if isinstance(item, dict)
        ],
        "gtm": _strings(business.get("gtm"), 8),
        "competition_questions": _strings(business.get("competition_questions"), 8),
        "areas": _area_ids(business.get("areas"), known) or _fallback_area(plan, ["S5", "S6"]),
    }

    ux = raw.get("ux") if isinstance(raw.get("ux"), dict) else {}
    screens = []
    for item in _items(ux.get("screens")):
        record = one(item, ["name", "purpose", "states"], ["P6", "P7"])
        if record and record["name"]:
            screens.append(record)
    out["ux"] = {
        "principles": _strings(ux.get("principles"), 8),
        "navigation": _text(ux.get("navigation"), 600),
        "screens": screens,
        "accessibility": _strings(ux.get("accessibility"), 8),
    }

    logic = raw.get("logic") if isinstance(raw.get("logic"), dict) else {}
    rules = []
    for item in _items(logic.get("rules")):
        record = one(item, ["rule", "why", "error"], ["P4"])
        if record and record["rule"]:
            rules.append(record)
    permissions = []
    for item in _items(logic.get("permissions"), 10):
        if isinstance(item, dict) and _text(item.get("role")):
            permissions.append({"role": _text(item.get("role"), 120), "can": _strings(item.get("can"), 8),
                                "cannot": _strings(item.get("cannot"), 8)})
    out["logic"] = {"rules": rules, "permissions": permissions,
                    "state_machines": _strings(logic.get("state_machines"), 8),
                    "edge_cases": _strings(logic.get("edge_cases"), 10)}

    data = raw.get("data") if isinstance(raw.get("data"), dict) else {}
    entities = []
    for item in _items(data.get("entities")):
        if not isinstance(item, dict) or not _text(item.get("name")):
            continue
        pii = _text(item.get("pii"), 20).lower()
        entities.append({"name": _text(item.get("name"), 120), "fields": _strings(item.get("fields"), 14, 80),
                         "pii": pii if pii in ("none", "personal", "sensitive") else "personal",
                         "retention": _text(item.get("retention"), 200)})
    out["data"] = {"entities": entities, "lifecycle": _strings(data.get("lifecycle"), 8),
                   "deletion": _text(data.get("deletion"), 400),
                   "areas": _area_ids(data.get("areas"), known) or _fallback_area(plan, ["T3", "R2"])}

    system = raw.get("system") if isinstance(raw.get("system"), dict) else {}
    out["system"] = {
        "architecture": _strings(system.get("architecture"), 8, 400),
        "services": _strings(system.get("services"), 10),
        "integrations": _strings(system.get("integrations"), 10),
        "nfr": [{"metric": _text(item.get("metric"), 120), "target": _text(item.get("target"), 120),
                 "why": _text(item.get("why"), 240)}
                for item in _items(system.get("nfr"), 10) if isinstance(item, dict)],
        "areas": _area_ids(system.get("areas"), known) or _fallback_area(plan, ["T2", "P5"]),
    }

    risks = []
    for item in _items(raw.get("risks")):
        record = one(item, ["risk", "trigger", "mitigation", "owner_role"], ["R1", "S10"])
        if record and record["risk"]:
            risks.append(record)
    out["risks"] = risks

    delivery = raw.get("delivery") if isinstance(raw.get("delivery"), dict) else {}
    milestones = []
    for item in _items(delivery.get("milestones"), 10):
        if not isinstance(item, dict) or not _text(item.get("name")):
            continue
        gate = _text(item.get("gate"), 4).upper()
        milestones.append({"name": _text(item.get("name"), 160),
                           "gate": gate if re.fullmatch(r"G[0-7]", gate) else "G2",
                           "exit_criteria": _strings(item.get("exit_criteria"), 6),
                           "long_lead": bool(item.get("long_lead"))})
    out["delivery"] = {"milestones": milestones, "critical_path": _strings(delivery.get("critical_path"), 8),
                       "team": _strings(delivery.get("team"), 10)}

    metrics = raw.get("metrics") if isinstance(raw.get("metrics"), dict) else {}
    out["metrics"] = {"north_star": _text(metrics.get("north_star"), 300),
                      "guardrails": _strings(metrics.get("guardrails"), 8),
                      "events": _strings(metrics.get("events"), 12)}

    for key, minimum in (("use_cases", MINIMUMS["use_cases"]), ("scenarios", MINIMUMS["scenarios"]),
                         ("flows", MINIMUMS["flows"]), ("risks", MINIMUMS["risks"])):
        if len(out[key]) < minimum:
            warnings.append(f"{key}: the model returned {len(out[key])}, the plan asks for {minimum}")
    if len(out["ux"]["screens"]) < MINIMUMS["screens"]:
        warnings.append(f"ux.screens: {len(out['ux']['screens'])} returned, {MINIMUMS['screens']} expected")
    if len(out["delivery"]["milestones"]) < MINIMUMS["milestones"]:
        warnings.append("delivery.milestones: fewer than the four a plan needs")
    if len(out["data"]["entities"]) < MINIMUMS["entities"]:
        warnings.append("data.entities: fewer than the three a plan needs")
    if len(out["logic"]["rules"]) < MINIMUMS["rules"]:
        warnings.append("logic.rules: fewer than the three a plan needs")

    # Unmarked figures are the most common way an invented fact slips through.
    blob = json.dumps(out, ensure_ascii=False)
    for match in re.findall(r"[^.\"]{0,60}(?:[$£€₦]\s?\d[^.\"]{0,40})", blob):
        if "[assumption]" not in match and "assumption" not in match:
            warnings.append("a figure appears without being marked [assumption]: " + match.strip()[:120])
            break

    return out, warnings


# ------------------------------------------------------------------ framework draft

def framework_sections(plan: dict, areas: Dict[str, dict]) -> dict:
    """A complete worksheet built from the plan, for when no model is configured or the call fails."""
    required = plan["required"]

    def area(area_id: str) -> dict:
        return areas.get(area_id, {})

    def pick(*candidates: str) -> List[str]:
        return [area_id for area_id in candidates if area_id in plan["area_states"]]

    def brief(ids: List[str], limit: int = 3) -> List[str]:
        out = []
        for area_id in ids[:limit]:
            item = area(area_id)
            if item:
                out.append(f"{area_id} {item['title']}: {item['requirement'][:220]}")
        return out

    screens = [areas[a]["title"] for a in pick("P6", "P7", "P8", "P9", "D10", "P1") if a in areas]
    gates = [{"name": f"{gate['id']} · {gate['title']}",
              "gate": gate["id"],
              "exit_criteria": [row["evidence"][:160] for row in gate["rows"][:4]],
              "long_lead": any("approval" in row["required"].lower() for row in gate["rows"])}
             for gate in plan["gates"]]

    return {
        "summary": {
            "title": (plan["idea"][:1].upper() + plan["idea"][1:110]) if plan["idea"] else "Untitled plan",
            "one_liner": plan["idea"],
            "audience": f"To be named. The framework requires one primary segment with excluded groups "
                        f"({', '.join(pick('S3'))}).",
            "problem": area("S2").get("requirement", ""),
            "solution": area("S1").get("requirement", ""),
            "success_metric": area("S8").get("requirement", ""),
            "areas": pick("S1", "S2", "S8"),
            "out_of_scope": [f"{a} {areas[a]['title']} — deferred: the trigger has not fired"
                             for a in plan["deferred"][:6]],
            "risks": [risk["risk"][:200] for risk in plan["risks"][:4]],
        },
        "use_cases": [{
            "name": f"Use case to define — {areas[a]['title']}",
            "actor": areas[a].get("roleLabel", ""),
            "goal": areas[a]["requirement"][:300],
            "preconditions": [], "steps": [], "alternatives": [], "postconditions": [],
            "areas": [a],
        } for a in pick("P1", "P2", "P4", "D10", "O2", "R6")][:6],
        "scenarios": [{
            "name": f"{kind} scenario to write — {areas[a]['title']}",
            "kind": kind,
            "narrative": f"Describe one concrete {kind} path through the product. The framework requires: "
                         f"{areas[a]['requirement'][:200]}",
            "expected": areas[a].get("evidence", "")[:200],
            "areas": [a],
        } for kind, a in (("happy", "P2"), ("failure", "T8"), ("abuse", "R6"), ("edge", "P7")) if a in areas],
        "flows": [{
            "name": f"Flow to model — {areas[a]['title']}",
            "trigger": areas[a]["requirement"][:200],
            "steps": [], "states": [], "errors": [], "areas": [a],
        } for a in pick("P2", "P7", "T2")][:3],
        "business": {
            "model": area("S5").get("requirement", ""),
            "pricing_metric": "To decide. The framework requires a pricing metric, packaging and the "
                              "purpose of any free tier (S5).",
            "packaging": [], "unit_economics": [], "gtm": [],
            "competition_questions": [
                "Who has already solved this, and what does their onboarding do that yours does not (S4)?",
                "What happens the week an incumbent copies the core loop (S4)?",
            ],
            "areas": pick("S5", "S6", "S4"),
        },
        "ux": {
            "principles": ["Every screen needs empty, loading, error and offline states (P7).",
                           "Accessibility target set before design, not after (P9)."],
            "navigation": "To design — the framework asks for a screen inventory walked end to end by "
                          "someone unfamiliar with the product (P6).",
            "screens": [{"name": title, "purpose": "To define.", "states": [], "areas": []} for title in screens],
            "accessibility": ["Contrast checked numerically; keyboard and screen-reader pass (P9)."],
        },
        "logic": {
            "rules": [{"rule": a, "why": areas[a]["requirement"][:200],
                       "error": areas[a].get("risks", "")[:160], "areas": [a]}
                      for a in pick("P4", "T3", "P1")],
            "permissions": [], "state_machines": [], "edge_cases": brief(pick("T8", "P7"), 4),
        },
        "data": {
            "entities": [{"name": title, "fields": [], "pii": "personal", "retention": "To decide"}
                         for title in [areas[a]["title"] for a in pick("T3", "R2")]] or
                        [{"name": "To model", "fields": [], "pii": "personal", "retention": "To decide"}],
            "lifecycle": brief(pick("T3", "R2"), 3),
            "deletion": area("R2").get("evidence", ""),
            "areas": pick("T3", "R2"),
        },
        "system": {
            "architecture": brief(pick("T2", "T1"), 4),
            "services": [], "integrations": [],
            "nfr": [{"metric": item["title"], "target": "To set", "why": item["requirement"][:200]}
                    for item in [area(a) for a in pick("P5", "T7")] if item],
            "areas": pick("T2", "P5"),
        },
        "risks": [{"risk": risk["risk"][:240], "trigger": "See the area's failure mode.",
                   "mitigation": "To decide.", "owner_role": "To assign",
                   "areas": [risk["area"]] if risk["area"] in areas else []}
                  for risk in plan["risks"]][:8],
        "delivery": {
            "milestones": gates,
            "critical_path": [f"{u['question']} — {u['how_to_resolve'][:120]}" for u in plan["unknowns"][:4]],
            "team": [f"{role['role']} — {role['areas']} areas" for role in plan["roles"][:8]],
        },
        "metrics": {
            "north_star": area("S8").get("requirement", ""),
            "guardrails": brief(pick("P12", "O1"), 4),
            "events": [],
        },
    }


# ------------------------------------------------------------------------- compose

def compose(idea: str, plan: dict, areas: Dict[str, dict], model: Optional[Model] = None,
            notes: str = "", per_section: Optional[bool] = None,
            progress: Optional[Callable[[str, int, int], None]] = None) -> dict:
    """Return {sections, meta}. Falls back to the framework draft, never to silence.

    Two ways to write, chosen automatically and honestly:

    * **One pass** — a strong model gets the whole schema and answers once. Fastest, best prose.
    * **Twelve passes** — a small or free model cannot emit a 7 000-token JSON object but can write
      the risks section. Each section is its own call, so one refusal costs one section.

    A chain (more than one model configured) always writes section by section. A single model starts
    with one pass and *falls back to sections* if that fails or comes back mostly empty — so naming
    one weak free model never means "no plan".
    """
    warnings: List[str] = []
    meta = {"generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "source": "framework", "model": "", "provider": "", "degraded": False,
            "warnings": warnings, "usage": {}, "sections": {key: "framework" for key in SECTIONS}}

    if not (model and model.available):
        meta["warnings"] = warnings
        return {"sections": framework_sections(plan, areas), "meta": meta}

    auto = per_section is None
    if per_section if not auto else sectioned(model):
        try:
            return _sectioned_result(idea, plan, areas, model, notes, warnings, meta, progress)
        except ModelError as error:
            warnings.append(f"every model failed, so this is the framework draft: {error}")
            meta.update({"degraded": True, "reason": str(error)})
            meta["warnings"] = warnings
            return {"sections": framework_sections(plan, areas), "meta": meta}

    # One pass first: fewer calls, better prose, and the right shape for a capable model.
    if progress:
        progress("all twelve sections in one pass", 0, len(SECTIONS))
    try:
        raw, _ = model.complete_json(SYSTEM_PROMPT, build_prompt(idea, plan, areas, notes),
                                     max_tokens=7000)
    except ModelError as error:
        if not auto:
            warnings.append(f"the model call failed, so this is the framework draft: {error}")
            meta.update({"degraded": True, "reason": str(error)})
            meta["warnings"] = warnings
            return {"sections": framework_sections(plan, areas), "meta": meta}
        # One pass failed. A weak model may still manage twelve smaller asks.
        warnings.append(f"one pass failed ({error}); writing section by section instead")
        try:
            return _sectioned_result(idea, plan, areas, model, notes, warnings, meta, progress)
        except ModelError as second:
            warnings.append(f"section-by-section failed too: {second}")
            meta.update({"degraded": True, "reason": str(second)})
            meta["warnings"] = warnings
            return {"sections": framework_sections(plan, areas), "meta": meta}

    sections, problems = validate(raw, plan)
    warnings.extend(problems)
    fallback = framework_sections(plan, areas)
    meta["sections"] = {key: "model" for key in SECTIONS}
    for key in SECTIONS:
        if (_is_empty(raw.get(key)) or _is_empty(sections.get(key))) and fallback.get(key):
            sections[key] = fallback[key]
            meta["sections"][key] = "framework"
            warnings.append(f"{key}: replaced with the framework draft")

    written = [key for key in SECTIONS if meta["sections"][key] == "model"]
    if auto and len(written) < len(SECTIONS) // 2:
        # Most of it came back empty. The model can still write single sections; ask it properly.
        warnings.append(f"one pass produced {len(written)} of {len(SECTIONS)} sections; "
                        f"writing the rest section by section")
        try:
            merged = _sectioned_result(idea, plan, areas, model, notes, warnings, meta, progress)
            merged["meta"]["notes_pass"] = "one pass, then sections"
            return merged
        except ModelError:
            pass  # the partial single pass is still better than nothing

    meta.update({"source": "model" if written else "framework",
                 "model": model.name, "provider": model.provider, "written": written})
    if len(written) < len(SECTIONS):
        meta["source"] = "mixed" if written else "framework"
        meta["from_framework"] = [key for key in SECTIONS if key not in written]
    return {"sections": sections, "meta": _with_usage(meta, model)}


def _sectioned_result(idea: str, plan: dict, areas: Dict[str, dict], model, notes: str,
                      warnings: List[str], meta: dict,
                      progress: Optional[Callable[[str, int, int], None]] = None) -> dict:
    sections, written, failed = compose_sectioned(idea, plan, areas, model, notes, progress=progress)
    warnings.extend(f"{key}: {reason}" for key, reason in failed)
    meta["sections"] = {key: ("model" if key in written else "framework") for key in SECTIONS}
    if not written:
        meta["degraded"] = True
        meta["warnings"] = warnings
        return {"sections": sections, "meta": meta}
    meta.update({"source": "model" if not failed else "mixed",
                 "model": model.name, "provider": model.provider,
                 "written": written, "from_framework": [key for key, _ in failed]})
    meta["degraded"] = False
    meta["warnings"] = warnings
    return {"sections": sections, "meta": _with_usage(meta, model)}


def _with_usage(meta: dict, model: object) -> dict:
    try:
        meta["usage"] = model.usage.as_dict()
    except Exception:  # pragma: no cover - a stub model without usage is not an error
        meta["usage"] = {}
    return meta


def compose_sectioned(idea: str, plan: dict, areas: Dict[str, dict], model: Model, notes: str = "",
                      sections: Optional[List[str]] = None,
                      progress: Optional[Callable[[str, int, int], None]] = None,
                      ) -> Tuple[dict, List[str], List[Tuple[str, str]]]:
    """The framework draft with each section replaced, where the model managed to write one.

    Returns (sections, written keys, [(key, why it stayed a draft)]). Nothing is lost when a model
    fails on one section: you get eleven written sections and one honest blank.
    """
    base = framework_sections(plan, areas)
    written: List[str] = []
    failed: List[Tuple[str, str]] = []
    order = sections or SECTIONS
    for index, key in enumerate(order, start=1):
        if progress:
            progress(key, index, len(order))
        try:
            result = compose_section(idea, plan, areas, model, key, notes=notes)
        except ModelError as error:
            failed.append((key, str(error)[:300]))
            continue
        if not _is_empty(result.get("content")):
            base[key] = result["content"]
            written.append(key)
        else:
            reason = "; ".join(result.get("warnings") or []) or "the model returned nothing usable"
            failed.append((key, reason[:300]))
    return base, written, failed


def compose_section(idea: str, plan: dict, areas: Dict[str, dict], model: Model, section: str,
                    notes: str = "") -> dict:
    """Regenerate one section, grounded the same way."""
    if section not in SECTIONS:
        raise ValueError(f"unknown section {section!r}; choose from {', '.join(SECTIONS)}")
    prompt = (build_prompt(idea, plan, areas, notes) + f"\n\nReturn ONLY the JSON for the key `{section}` "
              f"that belongs in the object described above, using the same field names. "
              f"A single object: no wrapper, no other keys.")
    raw, _ = model.complete_json(SYSTEM_PROMPT, prompt, max_tokens=2500)
    candidate = raw.get(section, raw)
    merged, warnings = validate({section: candidate}, plan)
    content = merged.get(section)
    # Emptiness is judged on what the model sent: the scaffold validate() returns always carries
    # area ids, which would make a section the model never wrote look written.
    if _is_empty(candidate) or _is_empty(content):
        content = None
    return {"section": section, "content": content, "warnings": warnings}


# ----------------------------------------------------------------- clarifying

CLARIFY_PROMPT = """You are the planning lead on this app. The plan below exists; it is broad and
deterministic. Your job is to ask the two or three questions whose answers would change it most.

Rules:
1. Ask only what the plan cannot already answer. If an assumption is already labelled in the plan,
   do not ask about it — ask what the assumption depends on.
2. Every question must be answerable by this person in a sentence or two. No research tasks.
3. Say what changes when they answer: which part of the plan moves, in words.
4. Never invent facts, never offer options you cannot justify, never ask more than three questions.
5. Cite the area ids the question is about, from the plan.

Return ONLY this JSON: {"questions": [{"question": "...", "why": "...", "areas": ["P4"]}]}"""


def clarify(idea: str, plan: dict, areas: Dict[str, dict], model: Optional[Model] = None,
            limit: int = 3, questions: Optional[List[dict]] = None) -> dict:
    """The questions this plan still needs answered, with where they came from.

    The framework already knows what it could not resolve — `plan["unknowns"]` carries the question
    and the move that closes it, and those questions have *options* the engine understands. So the
    deterministic floor is not a fallback: answer one of them and the plan actually moves.
    """
    catalogue = {question["id"]: question for question in (questions or [])}
    from_framework = []
    for item in plan.get("unknowns", [])[:limit]:
        known = catalogue.get(item.get("id", ""), {})
        from_framework.append({
            "id": f"f:{item.get('id', '')}",
            "question": item["question"],
            "why": item.get("how_to_resolve", ""),
            "areas": [],
            "source": "framework",
            # A framework question has the engine's own options, so the answer re-plans for real.
            "answer": "choice" if known else "text",
            "question_id": item.get("id", ""),
            "options": [{"value": option["value"], "label": option["label"]}
                        for option in known.get("options", [])],
        })

    if not (model and model.available):
        return {"questions": from_framework, "source": "framework",
                "note": "These are the plan's own unresolved questions; answering one changes the plan."}

    prompt = (build_prompt(idea, plan, areas) +
              f"\n\nAsk at most {limit} questions, each grounded in the plan above.")
    try:
        raw, _ = model.complete_json(CLARIFY_PROMPT, prompt, max_tokens=1200)
    except ModelError as error:
        return {"questions": from_framework, "source": "framework",
                "note": f"the model could not be asked ({error}); these come from the plan itself"}

    known_areas = set(plan.get("required", [])) | set(plan.get("conditional", {}))
    asked = []
    for index, item in enumerate(_items(raw.get("questions"), limit), start=1):
        if not isinstance(item, dict):
            continue
        question = _text(item.get("question"), 400)
        if not question:
            continue
        cited = [str(area) for area in (item.get("areas") or []) if str(area) in known_areas][:4]
        asked.append({"id": f"m{index}", "question": question, "why": _text(item.get("why"), 400),
                      "areas": cited, "source": "model", "answer": "text", "question_id": "",
                      "options": []})
    if not asked:
        return {"questions": from_framework, "source": "framework",
                "note": "the model returned no usable questions; these come from the plan itself"}

    seen = {item["question"].strip().lower() for item in asked}
    for item in from_framework:
        if len(asked) >= limit + 2:
            break
        if item["question"].strip().lower() not in seen:
            asked.append(item)
    return {"questions": asked, "source": "model", "note":
            "Written by the model against this plan, then the plan's own unresolved questions."}


# ------------------------------------------------------------------- export

def _bullets(items: List[str], limit: int = 12) -> str:
    return "\n".join(f"- {item}" for item in items[:limit] if item)


def render_document(plan: dict, composed: dict, meta: dict, areas: Dict[str, dict]) -> str:
    """The whole plan as one Markdown document: what the model wrote, then the framework behind it."""
    from planner.render import render as render_framework

    sections = composed
    summary = sections.get("summary", {})
    provenance = ("written by " + meta.get("model", "a model")) if meta.get("source") == "model" else \
        "a framework draft — connect a model to have this written out"
    if meta.get("degraded"):
        provenance += " (the model call failed; this draft was used instead)"

    out = [f"# {summary.get('title') or plan['idea']}", "",
           f"> {summary.get('one_liner') or plan['idea']}", "",
           f"*{provenance}. Generated {meta.get('generated_at', '')} from the idea and "
           f"{len(plan.get('inferred', {}))} assumption"
           f"{'' if len(plan.get('inferred', {})) == 1 else 's'}. Profile {plan['profile']['card']}, "
           f"nearest archetype {plan['archetype']['name'] or 'none'}, "
           f"{plan['counts']['required']} areas in scope.*", ""]

    if summary.get("audience") or summary.get("problem") or summary.get("solution"):
        out += ["## Summary", ""]
        for label, key in (("Who it is for", "audience"), ("The problem", "problem"),
                           ("The product", "solution"), ("How success is measured", "success_metric")):
            if summary.get(key):
                out.append(f"**{label}.** {summary[key]}")
                out.append("")
        if summary.get("risks"):
            out += ["**What could kill it.**", ""] + [_bullets(summary["risks"])] + [""]
        if summary.get("out_of_scope"):
            out += ["**Deliberately out of scope.**", ""] + [_bullets(summary["out_of_scope"])] + [""]
        if summary.get("areas"):
            out += [f"*Areas: {', '.join(summary['areas'])}*", ""]

    if sections.get("use_cases"):
        out += ["## Use cases", ""]
        for case in sections["use_cases"]:
            out += [f"### {case.get('name')}", "",
                    f"**Actor.** {case.get('actor') or '—'}  ",
                    f"**Goal.** {case.get('goal') or '—'}"]
            if case.get("preconditions"):
                out += ["", "**Before.**", ""] + [_bullets(case["preconditions"])]
            if case.get("steps"):
                out += ["", "**Steps.**", ""]
                out += [f"{index}. {step}" for index, step in enumerate(case["steps"], 1)]
            if case.get("alternatives"):
                out += ["", "**If it goes wrong.**", ""] + [_bullets(case["alternatives"])]
            if case.get("postconditions"):
                out += ["", "**After.**", ""] + [_bullets(case["postconditions"])]
            out += ["", f"*Areas: {', '.join(case.get('areas') or []) or '—'}*", ""]

    if sections.get("scenarios"):
        out += ["## Scenarios", "", "| Scenario | Kind | What happens | Expected |", "|---|---|---|---|"]
        for scenario in sections["scenarios"]:
            out.append(f"| {scenario.get('name')} | {scenario.get('kind')} | "
                       f"{(scenario.get('narrative') or '').replace('|', '/')} | "
                       f"{(scenario.get('expected') or '')[:160].replace('|', '/')} |")
        out.append("")

    if sections.get("flows"):
        out += ["## Flows", ""]
        for flow in sections["flows"]:
            out += [f"### {flow.get('name')}", "", f"*Trigger: {flow.get('trigger') or '—'}*", ""]
            for index, step in enumerate(flow.get("steps") or [], 1):
                detail = " · ".join(part for part in (step.get("system"), step.get("state")) if part)
                out.append(f"{index}. {step.get('step')}" + (f" — *{detail}*" if detail else ""))
            if flow.get("states"):
                out += ["", f"**States:** {', '.join(flow['states'])}"]
            if flow.get("errors"):
                out += ["", "**Failure paths:**"] + [_bullets(flow["errors"])]
            out += ["", f"*Areas: {', '.join(flow.get('areas') or []) or '—'}*", ""]

    business = sections.get("business") or {}
    out += ["## Business", ""]
    for label, key in (("Model", "model"), ("Pricing metric", "pricing_metric")):
        if business.get(key):
            out += [f"**{label}.** {business[key]}", ""]
    if business.get("packaging"):
        out += ["**Packaging.**", ""] + [_bullets(business["packaging"])] + [""]
    if business.get("unit_economics"):
        out += ["| Line | Assumption | How to verify |", "|---|---|---|"]
        for row in business["unit_economics"]:
            out.append(f"| {row.get('line')} | {row.get('assumption')} | {row.get('how_to_verify')} |")
        out.append("")
    if business.get("gtm"):
        out += ["**Go to market.**", ""] + [_bullets(business["gtm"])] + [""]
    if business.get("competition_questions"):
        out += ["**Questions to answer about competitors.** (The planner does not invent competitor facts.)", ""]
        out += [_bullets(business["competition_questions"])] + [""]

    ux = sections.get("ux") or {}
    out += ["## UI and UX", ""]
    if ux.get("navigation"):
        out += [f"**Navigation.** {ux['navigation']}", ""]
    if ux.get("screens"):
        out += ["| Screen | Purpose | States | Areas |", "|---|---|---|---|"]
        for screen in ux["screens"]:
            out.append(f"| {screen.get('name')} | {(screen.get('purpose') or '')[:160]} | "
                       f"{', '.join(screen.get('states') or [])} | {', '.join(screen.get('areas') or [])} |")
        out.append("")
    if ux.get("principles"):
        out += ["**Principles.**", ""] + [_bullets(ux["principles"])] + [""]
    if ux.get("accessibility"):
        out += ["**Accessibility.**", ""] + [_bullets(ux["accessibility"])] + [""]

    logic = sections.get("logic") or {}
    out += ["## Rules and logic", ""]
    if logic.get("rules"):
        out += ["| Rule | Why | What the user sees when it fails | Areas |", "|---|---|---|---|"]
        for rule in logic["rules"]:
            out.append(f"| {rule.get('rule')} | {rule.get('why')} | {rule.get('error')} | "
                       f"{', '.join(rule.get('areas') or [])} |")
        out.append("")
    if logic.get("permissions"):
        out += ["| Role | Can | Cannot |", "|---|---|---|"]
        for row in logic["permissions"]:
            out.append(f"| {row.get('role')} | {', '.join(row.get('can') or [])} | {', '.join(row.get('cannot') or [])} |")
        out.append("")
    if logic.get("edge_cases"):
        out += ["**Edge cases.**", ""] + [_bullets(logic["edge_cases"])] + [""]

    data = sections.get("data") or {}
    if data.get("entities"):
        out += ["## Data", "", "| Entity | Fields | Personal data | Retention |", "|---|---|---|---|"]
        for entity in data["entities"]:
            out.append(f"| {entity.get('name')} | {', '.join(entity.get('fields') or [])} | "
                       f"{entity.get('pii')} | {entity.get('retention')} |")
        out.append("")
    if data.get("lifecycle"):
        out += ["**Lifecycle.**", ""] + [_bullets(data["lifecycle"])] + [""]
    if data.get("deletion"):
        out += [f"**Deletion.** {data['deletion']}", ""]

    system = sections.get("system") or {}
    out += ["## System", ""]
    if system.get("architecture"):
        out += ["**Architecture.**", ""] + [_bullets(system["architecture"])] + [""]
    for label, key in (("Services", "services"), ("Integrations", "integrations")):
        if system.get(key):
            out += [f"**{label}.** " + "; ".join(system[key]), ""]
    if system.get("nfr"):
        out += ["| Metric | Target | Why this target |", "|---|---|---|"]
        for row in system["nfr"]:
            out.append(f"| {row.get('metric')} | {row.get('target')} | {row.get('why')} |")
        out.append("")

    if sections.get("risks"):
        out += ["## Risks", "", "| Risk | Trigger | Mitigation | Owner | Areas |", "|---|---|---|---|---|"]
        for risk in sections["risks"]:
            out.append(f"| {risk.get('risk')} | {risk.get('trigger')} | {risk.get('mitigation')} | "
                       f"{risk.get('owner_role')} | {', '.join(risk.get('areas') or [])} |")
        out.append("")

    delivery = sections.get("delivery") or {}
    if delivery.get("milestones"):
        out += ["## Delivery", "", "| Milestone | Gate | Exit criteria | Long lead |", "|---|---|---|---|"]
        for milestone in delivery["milestones"]:
            out.append(f"| {milestone.get('name')} | {milestone.get('gate')} | "
                       f"{'; '.join(milestone.get('exit_criteria') or [])} | "
                       f"{'yes' if milestone.get('long_lead') else 'no'} |")
        out.append("")
    if delivery.get("critical_path"):
        out += ["**Critical path.**", ""] + [_bullets(delivery["critical_path"])] + [""]

    metrics = sections.get("metrics") or {}
    if metrics.get("north_star") or metrics.get("guardrails"):
        out += ["## Metrics", ""]
        if metrics.get("north_star"):
            out += [f"**North star.** {metrics['north_star']}", ""]
        if metrics.get("guardrails"):
            out += ["**Guardrails.**", ""] + [_bullets(metrics["guardrails"])] + [""]

    out += ["---", "", "# Appendix — the framework this plan rests on", "",
            "Everything below is generated deterministically from `app-planning/`; the reasoning above "
            "must agree with it.", "",
            render_framework(plan, areas)]
    return "\n".join(out)
