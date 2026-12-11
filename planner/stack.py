"""Who owns what, and what the catalogue offers them.

The planner decides which roles are accountable for which areas — 26 roles on a marketplace plan.
The catalogue holds 267 repositories, each tagged with the roles it serves, its licence, its
maintenance state and the date it was verified. Joined, they answer the question the plan raises and
does not answer: *this area is mine — what do I build it with, and under what licence?*

The join is deliberately at the role, not the area. Claiming "this repository is the tool for
Payments" would be a guess dressed as fact; claiming "the catalogue lists these for the role that
owns Payments" is what the data actually says. No endorsement, nothing executed, licence as declared.
"""
from __future__ import annotations

from functools import lru_cache
from typing import Dict, List


@lru_cache(maxsize=1)
def _catalogue():
    """Parsed once per process: 267 rows and 1,060 assignments do not change while running."""
    try:
        from router.data import load
    except ImportError:  # pragma: no cover - the planner runs without router in some installs
        return None
    try:
        return load()
    except Exception:  # pragma: no cover - a broken catalogue must not break a plan
        return None


def recommend(plan: dict, areas: Dict[str, dict], limit: int = 3, permissive_only: bool = False,
              catalogue=None) -> dict:
    """{roles: [{id, role, family, pack, areas, repositories}], note, verified}"""
    cat = catalogue if catalogue is not None else _catalogue()
    if cat is None:
        return {"roles": [], "note": "the repository catalogue is not available in this install"}

    rows_by_role: Dict[str, List] = {}
    for row in cat.rows:
        for role in str(getattr(row, "role_ids", "")).split():
            rows_by_role.setdefault(role, []).append(row)

    owned: Dict[str, List[str]] = {}
    for area_id in plan.get("required", []):
        area = areas.get(area_id)
        if area:
            owned.setdefault(area.get("role", ""), []).append(area_id)

    roles: List[dict] = []
    for role in plan.get("roles", []):
        role_id = role.get("id", "")
        candidates = rows_by_role.get(role_id, [])
        if permissive_only:
            candidates = [row for row in candidates if getattr(row, "permissive", False)]
        # Quality first, then the freshest verification: a dead repository is a trap, not a tool.
        ranked = sorted(candidates, key=lambda row: (getattr(row, "quality", 0) or 0,
                                                     str(getattr(row, "last_verified", ""))),
                        reverse=True)
        roles.append({
            "id": role_id,
            "role": role.get("role", ""),
            "family": role.get("family", ""),
            "pack": role.get("primary_pack", ""),
            "areas": owned.get(role_id, []),
            "repositories": [{
                "name": getattr(row, "name", ""), "url": getattr(row, "url", ""),
                "domain": getattr(row, "domain", ""),
                "licence": getattr(row, "licence", ""),
                "maintenance": getattr(row, "maintenance", ""),
                "last_verified": str(getattr(row, "last_verified", "")),
                "type": getattr(row, "resource_type", ""),
                "security": str(getattr(row, "security", ""))[:160],
            } for row in ranked[:limit]],
        })
    return {
        "roles": roles,
        "note": ("A listing is not an endorsement: nothing here was executed, and each licence is the "
                 "one the repository declared when the catalogue verified it. Read it before copying code."),
        "verified": str(cat.verified_on()) if callable(getattr(cat, "verified_on", None)) else "",
    }


def render_markdown(report: dict, limit: int = 40) -> str:
    lines = ["## Roles, and what to build with", "",
             "For each role the plan holds accountable: the areas it owns and the resources the "
             "catalogue lists for it. Nothing here was run; a licence is a claim to check.", ""]
    for role in report.get("roles", [])[:limit]:
        repos = role.get("repositories") or []
        owned = role.get("areas") or []
        lines.append(f"**{role['role']}** — {len(owned)} area{'s' if len(owned) != 1 else ''}"
                     f"{' · ' + role['pack'] if role.get('pack') else ''}")
        if owned:
            lines.append(f"  areas: {', '.join(owned[:12])}{' …' if len(owned) > 12 else ''}")
        for repo in repos:
            lines.append(f"  - [{repo['name']}]({repo['url']}) · {repo['licence']} · "
                         f"{repo['maintenance'] or 'maintenance unknown'} · verified {repo['last_verified']}")
        lines.append("")
    if report.get("verified"):
        lines += [f"_Catalogue verified {report['verified']}. {report.get('note', '')}_", ""]
    return "\n".join(lines)
