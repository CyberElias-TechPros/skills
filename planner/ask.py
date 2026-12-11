"""Ask the plan a question and get its own words back.

There is no model here on purpose. A plan has a fixed, written body: areas with requirements and
evidence, gates with questions, roles, and twelve composed sections. Answering from those by retrieval
means every answer can be checked by opening the passage it came from — and when nothing matches, the
answer is "the plan does not say", which is the most useful sentence a planning tool can produce.

A paraphrase would be friendlier and would occasionally be wrong in a way nobody can see. This is the
honest trade: quotations with sources, or an admission.
"""
from __future__ import annotations

import math
import re
from typing import Any, Dict, List, Optional

STOP = {"the", "a", "an", "and", "or", "of", "to", "in", "on", "for", "is", "are", "was", "were",
        "it", "this", "that", "with", "as", "by", "at", "be", "from", "we", "our", "do", "does", "how",
        "what", "why", "when", "who", "which", "should", "would", "can", "could", "i", "you", "they",
        "there", "their", "not", "no", "yes", "if", "then", "than", "so", "but", "about", "into"}


def _words(text: str) -> List[str]:
    return [word for word in re.findall(r"[a-z0-9']+", str(text).lower()) if word not in STOP and len(word) > 2]


def _passages(plan: dict, composed: Optional[dict], areas: Optional[Dict[str, dict]]) -> List[dict]:
    """Every quotable statement the plan contains, with the source it should be cited by."""
    out: List[dict] = []
    for area_id in plan.get("required", []):
        area = (areas or {}).get(area_id) or {}
        if not area:
            continue
        title = area.get("title", area_id)
        if area.get("roleLabel"):
            out.append({"source": f"{area_id} · {title}", "id": area_id, "kind": "accountable role",
                        "text": f"{title} is owned by the {area['roleLabel']}."})
        for field, label in (("requirement", "requires"), ("evidence", "evidence that closes it"),
                             ("risks", "risks"), ("options", "options")):
            text = str(area.get(field) or "").strip()
            if text:
                out.append({"source": f"{area_id} · {title}", "id": area_id,
                            "kind": f"area {label}", "text": text})
    for question in plan.get("unknowns", []) or []:
        text = question.get("question") if isinstance(question, dict) else str(question)
        if text:
            out.append({"source": "Open question", "id": "unknown",
                        "kind": "unanswered question", "text": str(text)})
    for gate in plan.get("gates", []) or []:
        out.append({"source": f"{gate['id']} · {gate.get('title', '')}", "id": gate["id"],
                    "kind": "gate", "text": str(gate.get("question", ""))})
    for role in (plan.get("roles") or [])[:40]:
        if isinstance(role, dict):
            out.append({"source": f"Role · {role.get('label') or role.get('role')}", "id": role.get("id", ""),
                        "kind": "accountable role", "text": str(role.get("owns") or role.get("areas") or "")})
    for section, value in (composed or {}).items():
        _flatten(section.replace("_", " "), value, out)
    return [item for item in out if item["text"].strip()]


def _flatten(section: str, value: Any, out: List[dict], depth: int = 0) -> None:
    if depth > 3 or value in (None, "", [], {}):
        return
    if isinstance(value, str):
        if len(value.split()) >= 4:
            out.append({"source": f"Section · {section}", "id": f"section:{section}",
                        "kind": "composed section", "text": value.strip()})
        return
    if isinstance(value, (int, float, bool)):
        return
    if isinstance(value, dict):
        for key, item in value.items():
            if isinstance(item, str):
                text = f"{str(key).replace('_', ' ')}: {item}".strip()
                if len(text.split()) >= 4:
                    out.append({"source": f"Section · {section}", "id": f"section:{section}",
                                "kind": "composed section", "text": text})
            else:
                _flatten(section, item, out, depth + 1)
        return
    if isinstance(value, list):
        for item in value:
            if isinstance(item, str) and len(item.split()) >= 4:
                out.append({"source": f"Section · {section}", "id": f"section:{section}",
                            "kind": "composed section", "text": item.strip()})
            elif isinstance(item, dict):
                _flatten(section, item, out, depth + 1)


def ask(plan: dict, composed: Optional[dict], question: str, *, areas: Optional[Dict[str, dict]] = None,
        limit: int = 4) -> Dict[str, Any]:
    """Rank the plan's own passages against the question; quote the best, admit when nothing fits."""
    query = _words(question)
    passages = _passages(plan, composed, areas)
    if not query or not passages:
        return {"question": question, "answer": "", "passages": [], "grounded": False,
                "note": "Ask about something the plan covers — an area, a gate, a risk or a section."}

    document_frequency: Dict[str, int] = {}
    tokens = []
    for passage in passages:
        words = set(_words(passage["text"] + " " + passage["source"]))
        tokens.append(words)
        for word in words:
            document_frequency[word] = document_frequency.get(word, 0) + 1
    total = len(passages)

    # The rarest word in the question is the one that says what the question is about: "what evidence
    # closes privacy?" must find privacy, not every area that mentions evidence.
    present = {word for word in query if document_frequency.get(word)}
    title_words = set()
    for passage in passages:
        title_words.update(_words(passage["source"]))
    # The anchor is what the question is *about*: a word the plan uses, preferring one that appears in a
    # title (area, gate, role, section) over a verb that happens to be rare.
    ranked_terms = sorted(present, key=lambda word: (word in title_words,
                                                    math.log(1 + total / (1 + document_frequency.get(word, 0))),
                                                    len(word)), reverse=True)
    anchor = ranked_terms[0] if ranked_terms else ""

    seen_text = set()
    scored = []
    for passage, words in zip(passages, tokens):
        key = passage["text"].strip().lower()
        if key in seen_text:
            continue
        seen_text.add(key)
        if anchor and anchor not in words:
            continue
        source_words = set(_words(passage["source"]))
        score = 0.0
        for word in query:
            if word in words:
                weight = math.log(1 + total / (1 + document_frequency.get(word, 0)))
                # A match in the title is a stronger signal than the same word buried in a paragraph.
                score += weight * (1.6 if word in source_words else 1.0)
        if score:
            scored.append((score, passage))
    scored.sort(key=lambda pair: (-pair[0], pair[1]["id"]))
    if not scored:  # the anchor never appears: fall back to any overlap rather than say nothing
        for passage, words in zip(passages, tokens):
            if any(word in words for word in query):
                scored.append((0.5, passage))
    best = scored[:limit]
    threshold = max(0.9, 0.3 * len(query))
    kept = [{"source": passage["source"], "id": passage["id"], "kind": passage["kind"],
             "text": passage["text"], "score": round(score, 2)} for score, passage in best
            if score >= threshold]
    if not kept:
        return {"question": question, "answer": "", "passages": [], "grounded": False,
                "note": "The plan does not answer that. Nothing in its areas, gates or sections matched; "
                        "treat it as an open question and add it to the plan."}
    answer = " ".join(item["text"] for item in kept[:2])
    return {"question": question, "answer": answer, "passages": kept, "grounded": True,
            "note": "Quoted from the plan, not paraphrased: every sentence above can be checked at the "
                    "source shown."}
