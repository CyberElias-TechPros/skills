"""Review a plan against evidence.

A plan lists what must be true. A review asks what is true, and answers with the framework's own
rubric from GATES.md rather than a score: every required item is **E** (evidenced), **D** (decided,
not verified), **O** (open, with an owner and a date) or **X** (absent). A gate opens when no item is
X and no O item sits on the critical path — that is a rule, not a negotiation.

Four rules from GATES.md are enforced here, because they are the ones a meeting erodes first:

* evidence must be linkable — an artefact and a date, or it is not evidence;
* an unknown needs an owner *and* a date;
* self-signing is only permitted at G0–G2;
* conditions and waivers expire, and an expired condition reopens the gate.
"""
from __future__ import annotations

from datetime import date as date_type, timedelta
from typing import Dict, List, Optional

STATES = ("E", "D", "O", "X")
STATE_WORDS = {"E": "evidenced", "D": "decided", "O": "open with owner and date", "X": "absent"}
SELF_SIGNED_OK = {"G0", "G1", "G2"}          # G3 onward needs someone who did not build it
DECIDED_PASSES_UNTIL = {"G0", "G1", "G2", "G3"}  # D passes these gates only
STALE_DAYS = 180


def _date(value) -> Optional[date_type]:
    if not value:
        return None
    try:
        return date_type.fromisoformat(str(value)[:10])
    except ValueError:
        return None


def _classify(item: dict, today: date_type) -> dict:
    """Turn one register entry into a state with the reason it got there.

    An evidence date cannot be in the future; an open question's date is a due date, and may be.
    """
    artefact = (item.get("artefact") or "").strip()
    owner = (item.get("owner") or "").strip()
    url = (item.get("url") or "").strip()
    stated = str(item.get("state") or "").upper().strip()
    raw_date = item.get("date")
    stamp = _date(raw_date)

    if raw_date and stamp is None:
        return {"state": "X", "reasons": [f"“{raw_date}” is not a date (YYYY-MM-DD)"], "stale": False}
    if stated and stated not in STATES:
        return {"state": "X", "reasons": [f"unknown state “{stated}”; use E, D, O or X"], "stale": False}
    if stated == "X":
        return {"state": "X", "reasons": ["marked absent"], "stale": False}

    if stated == "O" or (not stated and not artefact and owner and stamp):
        if not owner:
            return {"state": "X", "reasons": ["open question with no owner — an unknown nobody owns"],
                    "stale": False}
        if not stamp:
            return {"state": "X", "reasons": ["open question with no date — undated unknown"], "stale": False}
        overdue = stamp < today
        reasons = [f"owner {owner}, due {stamp.isoformat()}" + (" (overdue)" if overdue else "")]
        return {"state": "O", "reasons": reasons, "stale": False}

    # E, D, or inferred from what the entry holds.
    if not artefact:
        return {"state": "X", "reasons": ["nothing recorded for this item"], "stale": False}
    if not stamp:
        return {"state": "X", "reasons": ["an artefact with no date is not evidence"], "stale": False}
    if stamp > today:
        return {"state": "X", "reasons": ["the evidence is dated in the future"], "stale": False}

    stale = today - stamp > timedelta(days=STALE_DAYS)
    reasons = ["linkable" if url else "no link — a reviewer cannot inspect it"]
    if stale:
        reasons.append(f"evidence is {(today - stamp).days} days old — re-confirm it")
    if not owner:
        reasons.append("no owner named")
    state = stated if stated in ("E", "D") else "E"
    if not stated:
        reasons.insert(0, "inferred from the artefact and date")
    return {"state": state, "reasons": reasons, "stale": stale}


def _waiver_for(waivers: List[dict], gate_id: str, required: str, today: date_type) -> Optional[dict]:
    for waiver in waivers:
        if waiver.get("gate") == gate_id and (waiver.get("item") in (None, required)):
            closes = _date(waiver.get("closes"))
            return {**waiver, "expired": bool(closes and closes < today), "closes_on": closes}
    return None


def review(plan: dict, register: Optional[dict] = None, today: Optional[str] = None) -> dict:
    register = register or {}
    stamp = _date(today) or date_type.today()
    items: Dict[str, dict] = register.get("items") or {}
    waivers: List[dict] = register.get("waivers") or []
    reviewed: Dict[str, dict] = register.get("gates") or {}

    gates = []
    blockers: List[dict] = []
    notes: List[str] = []

    for gate in plan["gates"]:
        gate_id = gate["id"]
        rows = []
        gate_reasons: List[str] = []
        failure_reasons: List[str] = []
        used_waivers: List[dict] = []
        conditions: List[str] = []
        failed = False

        for row in gate["rows"]:
            key = f"{gate_id}/{row['required']}"
            entry = items.get(key, {})
            verdict = _classify(entry, stamp)
            state = verdict["state"]
            waiver = _waiver_for(waivers, gate_id, row["required"], stamp)

            if waiver and waiver["expired"]:
                failed = True
                failure_reasons.append(
                    f"waiver for {row['required']} expired on {waiver['closes_on'].isoformat()}")
            elif waiver and state == "X":
                if not (waiver.get("control") or "").strip() or not (waiver.get("owner") or "").strip():
                    gate_reasons.append(
                        f"waiver for {row['required']} has no compensating control or no owner")
                else:
                    used_waivers.append(waiver)
                    conditions.append(f"{row['required']} waived until {waiver.get('closes', 'no date')}")

            if state == "X":
                if not (waiver and not waiver["expired"] and waiver.get("control") and waiver.get("owner")):
                    blockers.append({"gate": gate_id, "item": row["required"], "why": "; ".join(verdict["reasons"])})
                    gate_reasons.append(f"{row['required']}: {'; '.join(verdict['reasons'])}")
            elif state == "D":
                if gate_id not in DECIDED_PASSES_UNTIL:
                    gate_reasons.append(
                        f"{row['required']} is decided but not verified — that is enough for G0–G3, not for {gate_id}")
                    blockers.append({"gate": gate_id, "item": row["required"],
                                     "why": "decided, not verified"})
                else:
                    conditions.append(f"{row['required']} is decided, not yet verified")
            elif state == "O":
                if entry.get("critical"):
                    blockers.append({"gate": gate_id, "item": row["required"],
                                     "why": "open on the critical path"})
                    gate_reasons.append(f"{row['required']} is open on the critical path")
                else:
                    conditions.append(f"{row['required']} open until {entry.get('date')}")

            if verdict.get("stale"):
                conditions.append(f"{row['required']} evidence is stale")

            rows.append({"required": row["required"], "state": state, "state_word": STATE_WORDS[state],
                         "artefact": entry.get("artefact", ""), "url": entry.get("url", ""),
                         "date": entry.get("date", ""), "owner": entry.get("owner", ""),
                         "critical": bool(entry.get("critical")), "reasons": verdict["reasons"],
                         "waived": bool(waiver and state == "X" and not waiver["expired"])})

        reviewer = (reviewed.get(gate_id) or {}).get("reviewer", "")
        if gate_id not in SELF_SIGNED_OK and not reviewer:
            gate_reasons.append(f"{gate_id} needs a reviewer who did not build it — self-signing ends at G2")
            blockers.append({"gate": gate_id, "item": "reviewer", "why": "signed by the builder"})

        gate_reasons = failure_reasons + gate_reasons
        if failed:
            verdict_word = "failed"
        elif any(blocker["gate"] == gate_id for blocker in blockers):
            verdict_word = "blocked"
        elif used_waivers or conditions:
            verdict_word = "pass with conditions"
        else:
            verdict_word = "pass"

        gates.append({
            "id": gate_id, "title": gate["title"], "question": gate["question"],
            "verdict": verdict_word, "rows": rows, "reasons": gate_reasons,
            "waivers": [{"item": w.get("item"), "closes": w.get("closes"), "control": w.get("control"),
                         "owner": w.get("owner")} for w in used_waivers],
            "reviewer": reviewer,
        })

    opened = [gate["id"] for gate in gates if gate["verdict"] in ("pass", "pass with conditions")]
    current = next((gate["id"] for gate in gates if gate["verdict"] not in ("pass", "pass with conditions")), None)
    notes.append("A gate marked 'pass with conditions' is open only until its conditions expire.")
    if not items:
        notes.append("No register was supplied: every item is absent, so every gate is blocked. "
                     "Run with --template to get an empty register to fill in.")

    return {
        "idea": plan.get("idea", ""),
        "today": stamp.isoformat(),
        "gates": gates,
        "blockers": blockers,
        "summary": {
            "pass": sum(1 for gate in gates if gate["verdict"] == "pass"),
            "conditions": sum(1 for gate in gates if gate["verdict"] == "pass with conditions"),
            "blocked": sum(1 for gate in gates if gate["verdict"] == "blocked"),
            "failed": sum(1 for gate in gates if gate["verdict"] == "failed"),
            "open_gates": opened,
            "first_gate_not_open": current,
        },
        "notes": notes,
    }


def render_review(result: dict) -> str:
    summary = result["summary"]
    lines = [f"# Gate review — {result['idea']}", "",
             f"*Reviewed {result['today']}. States are the framework's own: E evidenced · D decided, "
             f"not verified · O open with owner and date · X absent.*", "",
             f"**{summary['pass']} open · {summary['conditions']} open with conditions · "
             f"{summary['blocked']} blocked · {summary['failed']} failed**", ""]

    if summary["first_gate_not_open"]:
        lines += [f"You can open {', '.join(summary['open_gates']) or 'no gate yet'}. "
                  f"The first gate you cannot open is **{summary['first_gate_not_open']}**.", ""]
    else:
        lines += ["Every gate in this plan is open. A passed gate is not a permanent state: if an "
                  "assumption behind it is falsified, reopen it.", ""]

    verdicts = {gate["id"]: gate["verdict"] for gate in result["gates"]}
    lines += ["| Gate | Verdict | What is missing |", "|---|---|---|"]
    for gate in result["gates"]:
        missing = "; ".join(gate["reasons"][:3]) or "—"
        lines.append(f"| {gate['id']} · {gate['title']} | **{verdicts[gate['id']]}** | {missing} |")
    lines.append("")

    for gate in result["gates"]:
        lines += [f"## {gate['id']} · {gate['title']} — {gate['verdict'].upper()}", "", f"*{gate['question']}*", ""]
        lines += ["| Required | State | Evidence | Date | Owner | Note |", "|---|---|---|---|---|---|"]
        for row in gate["rows"]:
            evidence = row["artefact"] or "—"
            if row["url"]:
                evidence = f"[{row['artefact'] or 'link'}]({row['url']})"
            lines.append(f"| {row['required']} | {row['state']} — {row['state_word']} | {evidence} | "
                         f"{row['date'] or '—'} | {row['owner'] or '—'} | {'; '.join(row['reasons']) or '—'} |")
        if gate["reviewer"]:
            lines += ["", f"Reviewed by {gate['reviewer']}."]
        lines.append("")

    if result["blockers"]:
        lines += ["## What has to change", ""]
        for blocker in result["blockers"]:
            lines.append(f"- **{blocker['gate']} · {blocker['item']}** — {blocker['why']}")
        lines.append("")

    lines += ["## Notes", ""]
    lines += [f"- {note}" for note in result["notes"]]
    lines += ["", "A waiver is a decision to proceed with a known gap. It records the gap, why proceeding "
                  "is worth it, the compensating control, who owns the risk and the date it closes — and a "
                  "waiver without a control is a failure, not a waiver.", ""]
    return "\n".join(lines)


def register_template(plan: dict) -> dict:
    """An empty register with every item this plan can be reviewed against."""
    items = {}
    for gate in plan["gates"]:
        for row in gate["rows"]:
            items[f"{gate['id']}/{row['required']}"] = {
                "state": "",
                "artefact": "",
                "url": "",
                "date": "",
                "owner": "",
                "critical": False,
            }
    return {
        "items": items,
        "gates": {gate["id"]: {"reviewer": "", "reviewed_on": ""} for gate in plan["gates"]},
        "waivers": [],
    }
