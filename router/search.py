"""Answer the question a person actually has: *which of these should I open first?*

Scoring is deliberately simple and inspectable — domain name, repository name,
description, role vocabulary — with a handful of curated aliases so that "WCAG",
"DPIA" or "SLO" land in the right pack. No embeddings, no network, no hidden reranker.
"""
from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Optional, Sequence

from .data import Catalogue, Row

STOPWORDS = {
    "a", "an", "the", "for", "to", "of", "in", "on", "and", "or", "with", "how", "do",
    "i", "we", "my", "our", "is", "are", "can", "what", "which", "that", "this", "it",
    "need", "want", "best", "good", "way", "use", "using", "should", "get", "make",
}

# Curated intent → pack aliases. Editorial, and deliberately small: a wrong alias is
# worse than no alias, because it makes the router confidently wrong.
ALIASES: Dict[str, str] = {
    "wcag": "A11Y", "aria": "A11Y", "screen": "A11Y", "reader": "A11Y", "a11y": "A11Y",
    "contrast": "A11Y", "eaa": "A11Y", "disability": "A11Y", "keyboard": "A11Y",
    "accessib": "A11Y", "accessible": "A11Y", "accessibility": "A11Y", "audit": "A11Y",
    "gdpr": "PRIV", "ndpa": "PRIV", "ndpr": "PRIV", "dpia": "PRIV", "consent": "PRIV",
    # "retention" reads two ways (data retention, user retention); it is scored as growth below,
    # because that is what someone typing it into an app-planning search usually means.
    "privacy": "PRIV", "dsar": "PRIV", "anonymise": "PRIV",
    "threat": "SEC", "pentest": "SEC", "vulnerability": "SEC", "cve": "SEC",
    "asvs": "SEC", "secrets": "SEC", "sbom": "SEC", "supply": "SEC", "owasp": "SEC",
    "slo": "SRE", "sre": "SRE", "kubernetes": "SRE", "terraform": "SRE", "incident": "SRE",
    "deploy": "SRE", "observability": "SRE", "runbook": "SRE",
    "api": "BE", "graphql": "BE", "rest": "BE", "database": "BE", "queue": "BE",
    "auth": "BE", "backend": "BE", "endpoint": "BE",
    "react": "FE", "frontend": "FE", "bundler": "FE", "css": "FE", "component": "FE",
    "state": "FE", "form": "FE", "validation": "FE",
    "test": "QA", "testing": "QA", "e2e": "QA", "coverage": "QA", "load": "QA",
    "flaky": "QA", "qa": "QA", "mutation": "QA",
    "etl": "DATA", "warehouse": "DATA", "analytics": "DATA", "metrics": "DATA",
    "lineage": "DATA", "dbt": "DATA", "pipeline": "DATA", "dashboard": "DATA",
    "model": "AI", "llm": "AI", "rag": "AI", "eval": "AI", "inference": "AI",
    "embedding": "AI", "fine": "AI", "training": "AI", "ml": "AI",
    "roadmap": "PD", "prd": "PD", "interview": "PD", "research": "PD", "survey": "PD",
    "discovery": "PD", "feedback": "PD", "persona": "PD", "jtbd": "PD",
    "design": "UX", "figma": "UX", "prototype": "UX", "motion": "UX", "icon": "UX",
    "tokens": "UX", "typography": "UX", "wireframe": "UX",
    "seo": "GROWTH", "campaign": "GROWTH", "email": "GROWTH", "funnel": "GROWTH",
    "cro": "GROWTH", "attribution": "GROWTH", "retention": "GROWTH", "growth": "GROWTH",
    "support": "SUPPORT", "helpdesk": "SUPPORT", "docs": "SUPPORT", "copy": "SUPPORT",
    "writing": "SUPPORT", "localisation": "SUPPORT", "translation": "SUPPORT",
    "skill": "AGENT", "skills": "AGENT", "agent": "AGENT", "claude": "AGENT",
    "copilot": "AGENT", "cursor": "AGENT", "prompt": "AGENT",
}


SUFFIXES = ("ability", "ibility", "able", "ible", "ance", "ence", "ing", "ed", "es", "s", "ity")


def alias_of(token: str) -> Optional[str]:
    """Everyday words are not in ALIASES verbatim ("accessible", "accessibility"). Try stems."""
    if token in ALIASES:
        return ALIASES[token]
    for suffix in SUFFIXES:
        if token.endswith(suffix) and len(token) > len(suffix) + 3:
            stem = token[: -len(suffix)]
            for candidate in (stem, stem + "e", stem + "y"):
                if candidate in ALIASES:
                    return ALIASES[candidate]
    return None


def tokens(text: str) -> List[str]:
    return [t for t in re.split(r"[^a-z0-9+#.]+", text.lower()) if t and t not in STOPWORDS]


def _overlap(query: Iterable[str], text: str) -> List[str]:
    hay = set(tokens(text))
    return [t for t in query if t in hay]


@dataclass
class Hit:
    row: Row
    score: float
    why: List[str] = field(default_factory=list)

    @property
    def word_matched(self) -> bool:
        """True when a query word matched this row, not just its pack."""
        return any(not reason.startswith("pack ") for reason in self.why)

    def as_dict(self) -> Dict[str, object]:
        return {
            "repo": self.row.slug, "url": self.row.url, "pack": self.row.pack or "",
            "domain": self.row.domain, "type": self.row.resource_type,
            "licence": self.row.licence, "maintenance": self.row.maintenance,
            "quality": self.row.quality, "skill_files": self.row.skill_files,
            "verified": self.row.last_verified, "score": round(self.score, 2),
            "confidence": "word-match" if self.word_matched else "pack-only",
            "why": self.why,
        }


def _document(row: Row, description: str) -> set:
    return set(tokens(f"{row.name} {row.domain} {description}"))


def search(cat: Catalogue, query: str, limit: int = 5, licence: str = "any",
           agent_only: bool = False, active_only: bool = False) -> List[Hit]:
    q = tokens(query)
    if not q:
        return []
    packs = {a for a in (alias_of(t) for t in q) if a}
    docs = {row.url: _document(row, cat.verification.get(row.slug, {}).get("description", ""))
            for row in cat.rows}
    total = max(len(docs), 1)
    # Inverse document frequency, so that "testing" cannot outrank "load" just by being
    # the name of a whole pack.
    idf = {}
    for token in q:
        df = sum(1 for doc in docs.values() if token in doc)
        idf[token] = max(0.6, math.log(total / (1 + df)))

    df = {token: sum(1 for doc in docs.values() if token in doc) for token in q}
    known = [token for token in q if df[token]]
    rarest = min(known, key=lambda t: df[t]) if known else None
    rarest_idf = idf[rarest] if rarest else 0.0

    hits: List[Hit] = []
    for row in cat.rows:
        description = cat.verification.get(row.slug, {}).get("description", "")
        score, why = 0.0, []
        if cat.pack_of(row) in packs:
            score += 8 * max(idf[t] for t in q if alias_of(t) == cat.pack_of(row))
            why.append(f"pack {cat.pack_of(row)} matches your wording")
        name_hits = _overlap(q, row.name.replace("-", " "))
        if name_hits:
            score += 5 * sum(idf[t] for t in name_hits)
            why.append("name: " + ", ".join(name_hits))
        domain_hits = _overlap(q, row.domain)
        if domain_hits:
            score += 2.5 * sum(idf[t] for t in domain_hits)
            why.append("domain: " + ", ".join(domain_hits))
        desc_hits = _overlap(q, description)
        if desc_hits:
            score += 2.5 * sum(idf[t] for t in desc_hits[:4])
            why.append("description: " + ", ".join(desc_hits[:4]))
        if score == 0:
            continue
        score += (row.quality - 3) * 0.8
        if row.maintenance == "archived":
            score -= 4.0
            why.append("archived")
        elif row.maintenance == "dormant":
            score -= 2.5
            why.append("dormant: check it still applies")
        if rarest and rarest in (name_hits + desc_hits):
            score += 3 * rarest_idf
            why.append(f'specific: "{rarest}"')
        if row.resource_type == "Agent skill":
            score += 0.5
        if licence == "permissive" and not row.permissive:
            continue
        if agent_only and row.resource_type != "Agent skill":
            continue
        if active_only and row.maintenance != "active":
            continue
        hits.append(Hit(row, score, why))
    hits.sort(key=lambda h: (-h.score, -h.row.quality, h.row.name))
    return hits[:limit]


def explain(hit: Hit) -> str:
    row = hit.row
    bits = [f"[{row.domain}] {row.resource_type}", f"Q{row.quality}"]
    bits.append(row.licence if not row.unlicensed else "NO LICENCE")
    bits.append(row.maintenance)
    if row.skill_files:
        bits.append(f"{row.skill_files} skills")
    return " · ".join(bits)


def render_text(hits: Sequence[Hit], query: str, verified: str) -> str:
    if not hits:
        return (f"No repository in the directory answers “{query}”.\n"
                "That is a real answer: the corpus is 267 curated rows, not the ecosystem.\n"
                "Try a broader phrase, or open directory/INDEX.md for the by-task routes.")
    lines = [f"{len(hits)} answer(s) for “{query}” — catalogue verified {verified}", ""]
    for i, hit in enumerate(hits, 1):
        lines.append(f"{i}. {hit.row.slug}  ({explain(hit)})")
        lines.append(f"   {hit.row.url}")
        lines.append(f"   because: {'; '.join(hit.why[:3])}")
        if not hit.word_matched:
            lines.append("   note: no repository in this pack names your words — this is the pack's curated opener")
    lines.append("")
    lines.append("Every row is a link and a date, not an endorsement. Read the licence before you copy code.")
    return "\n".join(lines)
