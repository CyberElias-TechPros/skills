"""Starter compliance artefacts, generated from the plan and labelled as what they are.

These are not legal advice, not a certification and not a completed DPIA: they are the documents a
team has to fill in, pre-populated from what the framework already obliges — the data categories, the
risky processing, the roles accountable, the security and accessibility areas in scope. Every blank is
marked `TODO`, every row names the area that owns it, and every document says who must review it.

Deterministic: the same plan and answers produce the same pack, so a diff between two packs is a real
change and not a different afternoon's prose.
"""
from __future__ import annotations

from datetime import date
from typing import Any, Dict, List, Optional

CAVEAT = ("Generated from the planning framework, not from legal advice. It is a starting document "
          "that the accountable role must review, complete and sign; an uncompleted row is a TODO, "
          "not a satisfied requirement.")

# WCAG 2.2 AA, grouped by principle. Short names only: the checklist checks, it does not teach.
WCAG = {
    "Perceivable": [
        ("1.1.1", "Non-text content has a text alternative"),
        ("1.2.2", "Prerecorded video has captions"),
        ("1.3.1", "Structure and relationships are in the markup, not only the layout"),
        ("1.4.3", "Text contrast is at least 4.5:1 (3:1 for large text)"),
        ("1.4.4", "Text resizes to 200% without loss of content"),
        ("1.4.11", "Non-text contrast for controls and states is at least 3:1"),
        ("1.4.12", "Content survives 400% zoom and text spacing overrides"),
    ],
    "Operable": [
        ("2.1.1", "Everything works from a keyboard"),
        ("2.1.2", "No keyboard trap"),
        ("2.2.1", "Time limits can be extended or turned off"),
        ("2.3.1", "Nothing flashes more than three times a second"),
        ("2.4.3", "Focus order is logical"),
        ("2.4.7", "Focus is always visible"),
        ("2.4.11", "Focus is not hidden behind sticky headers or footers"),
        ("2.5.8", "Targets are at least 24×24 CSS pixels"),
    ],
    "Understandable": [
        ("3.1.1", "The page language is declared"),
        ("3.2.3", "Navigation is consistent across pages"),
        ("3.3.1", "Errors are identified in text, not only in colour"),
        ("3.3.2", "Every input has a label or instructions"),
        ("3.3.7", "Nothing asks for information twice in one flow"),
    ],
    "Robust": [
        ("4.1.1", "Markup parses without duplicate attributes or IDs"),
        ("4.1.2", "Name, role and value are exposed for every control"),
        ("4.1.3", "Status messages are announced without stealing focus"),
    ],
}

# OWASP ASVS 4.0 chapters, at the level most products need. Evidence column is what an auditor asks for.
ASVS = [
    ("V1", "Architecture, design and threat modelling", "threat model, trust boundaries, data-flow diagram"),
    ("V2", "Authentication", "credential policy, MFA decision, reset flow, session timeout"),
    ("V3", "Session management", "cookie flags, rotation on privilege change, logout invalidation"),
    ("V4", "Access control", "role matrix, per-object authorisation tests, deny-by-default proof"),
    ("V5", "Validation, sanitisation and encoding", "input schema, output encoding, file-upload rules"),
    ("V6", "Stored cryptography", "key management, algorithm choices, rotation and retirement"),
    ("V7", "Error handling and logging", "log contents, PII redaction, alerting, retention"),
    ("V8", "Data protection", "classification, encryption at rest and in transit, minimisation"),
    ("V9", "Communication", "TLS configuration, certificate handling, outbound allow-list"),
    ("V10", "Malicious code", "dependency review, integrity checks, supply-chain policy"),
    ("V11", "Business logic", "abuse cases, rate limits, anti-automation, invariant tests"),
    ("V12", "Files and resources", "upload limits, content-type checks, serving policy"),
    ("V13", "API and web service", "authz per endpoint, schema validation, versioning"),
    ("V14", "Configuration", "hardening baseline, secret management, debug off in production"),
]


def _in_scope(plan: dict, area_id: str) -> bool:
    return area_id in set(plan.get("required") or [])


def _area(areas: Optional[Dict[str, dict]], area_id: str) -> dict:
    return (areas or {}).get(area_id) or {}


def _entities(composed: Optional[dict]) -> List[dict]:
    data = (composed or {}).get("data") or {}
    seen, out = set(), []
    for item in data.get("entities") or []:
        name = str(item.get("name") or "").strip()
        if not name or name.lower() in seen:
            continue
        seen.add(name.lower())
        out.append({"name": name, "fields": item.get("fields") or [],
                    "pii": item.get("pii") or "TODO: classify",
                    "retention": item.get("retention") or "TODO: decide"})
    return out


def _dpia(plan: dict, composed: Optional[dict], today: str, areas: Optional[Dict[str, dict]] = None) -> str:
    profile = plan.get("profile") or {}
    assurance = (profile.get("assurance") or {}).get("tier", "")
    privacy = _in_scope(plan, "R2")
    lines = [f"# Data protection impact assessment — {plan.get('idea', '')}", "",
             f"Status: **starter** · generated {today} · assurance tier {assurance}", "",
             f"> {CAVEAT}", "",
             "## 1. What processing, and why", "",
             f"**The product.** {plan.get('idea', '')}", "",
             "| Question | Answer |", "|---|---|",
             "| Nature of the processing | TODO: what is collected, inferred, shared or published |",
             "| Scope | TODO: how many people, how often, how sensitive |",
             "| Context | TODO: relationship, imbalance of power, vulnerable groups |",
             "| Purpose | TODO: the outcome the processing serves |", ""]

    if privacy:
        area = _area(areas, "R2")
        lines += ["### What the framework requires here", "", str(area.get("requirement") or "").strip(), "",
                  f"Accountable: {area.get('roleLabel') or 'privacy lead'}. "
                  f"Evidence: {area.get('evidence') or ''}".rstrip(), ""]

    lines += ["## 2. Is a DPIA required?", "",
              "High-risk indicators (UK ICO / GDPR Art. 35(3)): systematic monitoring, large-scale "
              "special-category data, automated decisions with legal effect, vulnerable subjects, "
              "innovative technology, data matching across sources, blocking access to a service.", "",
              "| Indicator | Applies? | Why |", "|---|---|---|"]
    indicators = ["Systematic monitoring of a public area or behaviour",
                  "Special-category or criminal-offence data",
                  "Automated decisions with legal or similarly significant effect",
                  "Vulnerable data subjects (children, patients, employees under monitoring)",
                  "New technology or novel use of data",
                  "Matching or combining datasets from different sources",
                  "Preventing someone from exercising a right or using a service"]
    for indicator in indicators:
        lines.append(f"| {indicator} | TODO | |")
    lines += ["", "If any row is yes, the DPIA is mandatory before the processing starts. The "
                  "accountable role signs below; nobody else can close this.", ""]

    entities = _entities(composed)
    lines += ["## 3. Data inventory", ""]
    if entities:
        lines += ["| Data category | Fields | Personal data | Retention | Lawful basis | Recipients | Transfers |",
                  "|---|---|---|---|---|---|---|"]
        for entity in entities:
            fields = ", ".join(str(field) for field in entity["fields"][:4]) or "TODO"
            lines.append(f"| {entity['name']} | {fields} | {entity['pii']} | {entity['retention']} "
                         f"| TODO | TODO | TODO |")
    else:
        lines += ["No data entities are recorded in this version: run the data section with a model, "
                  "or list every category here by hand.", "",
                  "| Data category | Fields | Personal data | Retention | Lawful basis | Recipients | Transfers |",
                  "|---|---|---|---|---|---|---|", "| TODO | TODO | TODO | TODO | TODO | TODO | TODO |"]
    lines.append("")

    lines += ["## 4. Necessity and proportionality", "",
              "- Purpose limitation: is each field used for the purpose it was collected for? TODO",
              "- Minimisation: which fields could be dropped or aggregated without losing the outcome? TODO",
              "- Accuracy: who corrects a wrong record, and how do they find out it is wrong? TODO",
              "- Storage limitation: what deletes each category, including backups and processors? TODO",
              "- Rights: how does someone get, correct, export or delete their data — with what SLA? TODO",
              "- Processors: which vendors touch the data, and what contract covers them? TODO",
              "- Transfers: does data leave the region, and on what mechanism? TODO", ""]

    risk_areas = [ _area(areas, area_id) for area_id in ("R2", "R1", "R4", "R9", "R10")
                  if _in_scope(plan, area_id) and _area(areas, area_id) ]
    lines += ["## 5. Risks the framework already names", "",
              "| Risk | Source area | Owner | Mitigation | Residual |", "|---|---|---|---|---|"]
    for area in risk_areas:
        for risk in [part.strip() for part in str(area.get("risks", "")).split("·") if part.strip()][:3]:
            lines.append(f"| {risk} | {area['id']} {area['title']} | {area.get('roleLabel', '')} | TODO | TODO |")
    if not risk_areas:
        lines.append("| TODO: the risk this processing creates | — | — | TODO | TODO |")
    lines.append("")

    lines += ["## 6. Consultation and sign-off", "",
              "| Role | Name | Date | Decision |", "|---|---|---|---|",
              "| Privacy lead / DPO | TODO | TODO | TODO |",
              "| Security lead | TODO | TODO | TODO |",
              "| Product owner | TODO | TODO | TODO |", "",
              f"Review this DPIA at the next gate review and whenever the processing changes. {CAVEAT}", ""]
    return "\n".join(lines)


def _data_map(plan: dict, composed: Optional[dict], today: str) -> str:
    entities = _entities(composed)
    lines = [f"# Data map — {plan.get('idea', '')}", "",
             f"Generated {today} from this version's plan. {CAVEAT}", "",
             "## Entities", ""]
    if entities:
        lines += ["| Entity | Fields | Personal data | Retention | Store / processor | Access | Deleted by |",
                  "|---|---|---|---|---|---|---|"]
        for entity in entities:
            fields = ", ".join(str(field) for field in entity["fields"][:5]) or "TODO"
            lines.append(f"| {entity['name']} | {fields} | {entity['pii']} | {entity['retention']} "
                         f"| TODO | TODO | TODO |")
    else:
        lines += ["No data entities are recorded in this version, so the table below is empty on purpose: "
                  "run the data section with a model, or list each category by hand.", "",
                  "| Entity | Fields | Personal data | Retention | Store / processor | Access | Deleted by |",
                  "|---|---|---|---|---|---|---|", "| TODO | TODO | TODO | TODO | TODO | TODO | TODO |"]
    lines += ["", "## Flows", "",
              "For each flow: from → to, what crosses, why, and what protects it.", "",
              "| Flow | Data | Purpose | Lawful basis | Protection | Retention at rest |",
              "|---|---|---|---|---|---|", "| TODO | TODO | TODO | TODO | TODO | TODO |", "",
              "## Boundaries", "",
              "- Where does the data live (region, service, vendor)? TODO",
              "- What leaves the system, to whom, and under what contract? TODO",
              "- What is deleted when an account closes — including backups, logs and analytics? TODO", ""]
    lifecycle = ((composed or {}).get("data") or {}).get("lifecycle") or []
    if lifecycle:
        lines += ["## Lifecycle notes from this version", ""] + [f"- {note}" for note in lifecycle[:12]] + [""]
    return "\n".join(lines)


def _accessibility(plan: dict, today: str, areas: Optional[Dict[str, dict]] = None) -> str:
    in_scope = _in_scope(plan, "P9")
    verdict = ("Accessibility is required in this plan (P9)." if in_scope else
               "Accessibility is not in this plan's required scope — check whether it should be, before "
               "a buyer asks.")
    lines = [f"# Accessibility conformance checklist (WCAG 2.2 AA) — {plan.get('idea', '')}", "",
             f"Generated {today}. {verdict}",
             "", f"> {CAVEAT}", "",
             "| Ref | Check | Evidence | Verdict |", "|---|---|---|---|"]
    for principle, items in WCAG.items():
        lines.append(f"| **{principle}** | | | |")
        for ref, check in items:
            lines.append(f"| {ref} | {check} | TODO | not checked |")
    lines += ["", "## Also required by EN 301 549 / most public-sector buyers", "",
              "- Accessibility statement published, with a contact route for problems.",
              "- Documented testing with assistive technology (screen reader, keyboard only, zoom).",
              "- Purchasing: accessibility asked of every third-party component, in writing.",
              "", f"Owner: {_area(areas, 'P9').get('roleLabel') or 'design lead'}. "
              "A checklist with no evidence is not conformance.", ""]
    return "\n".join(lines)


def _security(plan: dict, today: str, areas: Optional[Dict[str, dict]] = None) -> str:
    required = set(plan.get("required") or [])
    lines = [f"# Security verification checklist (OWASP ASVS 4.0 shape) — {plan.get('idea', '')}", "",
             f"Generated {today}. Areas in scope: "
             + ", ".join(sorted(area for area in ("R1", "R9", "R12", "P5") if area in required))
             + ".", "", f"> {CAVEAT}", "",
             "| Chapter | What it covers | Evidence to attach | Verdict |", "|---|---|---|---|"]
    for ref, title, evidence in ASVS:
        lines.append(f"| {ref} | {title} | {evidence} | not verified |")
    lines += ["", "## The five that fail most often at this size", "",
              "- Authorisation checked per object, not per page (V4).",
              "- Secrets out of the repository and out of logs (V14, V7).",
              "- Dependency review on every merge, with a fix window (V10).",
              "- Rate limits and anti-automation on anything that costs money or sends mail (V11).",
              "- Backups restored in a test, not assumed (V8, and R9 for the recovery path).", "",
              "Owner: " + (_area(areas, "R1").get("roleLabel") or "security lead")
              + ". Verification means evidence, not intention.", ""]
    return "\n".join(lines)


def pack(plan: dict, composed: Optional[dict] = None, *, today: Optional[str] = None,
         areas: Optional[Dict[str, dict]] = None) -> Dict[str, Any]:
    """The four documents, plus the index that says what they are and who signs them."""
    day = today or date.today().isoformat()
    documents = [
        {"id": "dpia", "title": "Data protection impact assessment", "filename": "dpia.md",
         "owner": "Privacy lead / DPO", "markdown": _dpia(plan, composed, day, areas)},
        {"id": "data-map", "title": "Data map", "filename": "data-map.md",
         "owner": "Data owner", "markdown": _data_map(plan, composed, day)},
        {"id": "wcag", "title": "Accessibility checklist (WCAG 2.2 AA)", "filename": "accessibility.md",
         "owner": "Design lead", "markdown": _accessibility(plan, day, areas)},
        {"id": "asvs", "title": "Security checklist (ASVS)", "filename": "security.md",
         "owner": "Security lead", "markdown": _security(plan, day, areas)},
    ]
    index = [f"# Compliance starter pack — {plan.get('idea', '')}", "",
             f"Generated {day}. Four documents a team has to complete, pre-filled from the plan.", "",
             CAVEAT, "",
             "| Document | Who must review | Rows left to fill |", "|---|---|---|"]
    for document in documents:
        pending = document["markdown"].count("TODO") + document["markdown"].count("not checked") \
            + document["markdown"].count("not verified")
        index.append(f"| {document['title']} (`{document['filename']}`) | {document['owner']} | {pending} |")
    in_scope = [area for area in ("R2", "P9", "R1", "R4", "R10") if _in_scope(plan, area)]
    index += ["", f"Areas that make these documents necessary: {', '.join(in_scope) or 'none in scope'}.", ""]
    return {"idea": plan.get("idea", ""), "generated_on": day, "documents": documents,
            "index": "\n".join(index), "caveat": CAVEAT,
            "missing": sum(len([line for line in document["markdown"].splitlines()
                                if "TODO" in line or "not checked" in line or "not verified" in line])
                           for document in documents)}
