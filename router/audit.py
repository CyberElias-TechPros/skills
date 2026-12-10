"""Capability audit: what a stated scope implies, and what it does not cover.

Input is a set of areas (the 72 in app-planning/MASTER.md) or roles (the 53 in
app-planning/roles/). Output is a coverage report: which domains are engaged, which
repositories to open for each, and — the point of the exercise — which domains are
left uncovered and therefore who must own them.
"""
from __future__ import annotations

import csv
import os
from dataclasses import dataclass, field
from typing import Dict, Iterable, List, Optional, Sequence

from .data import Catalogue, REPO, Row

DOMAIN_ORDER = ["PD", "AI", "UX", "SEC", "A11Y", "PRIV", "FE", "QA", "BE", "SRE", "DATA", "GROWTH", "SUPPORT"]


def ownership_path() -> Optional[str]:
    for candidate in (
        os.path.join(REPO, "app-planning", "roles", "ownership.csv"),
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "ownership.csv"),
        os.path.join(os.path.dirname(REPO), "app-planning", "roles", "ownership.csv"),
    ):
        if os.path.isfile(candidate):
            return candidate
    return None


@dataclass
class Area:
    area: str
    layer: str
    accountable_role: str
    role_id: str
    consulted_ids: str


@dataclass
class Coverage:
    pack: str
    domain: str
    roles: List[str] = field(default_factory=list)
    areas: List[str] = field(default_factory=list)
    opener: List[Row] = field(default_factory=list)

    @property
    def covered(self) -> bool:
        return bool(self.roles)


@dataclass
class Audit:
    scope: str
    roles: List[str]
    areas: List[Area]
    coverage: Dict[str, Coverage]
    unknown_roles: List[str] = field(default_factory=list)
    unknown_areas: List[str] = field(default_factory=list)

    @property
    def gaps(self) -> List[Coverage]:
        return [c for c in self.coverage.values() if c.pack != "AGENT" and not c.covered]

    def as_dict(self) -> Dict[str, object]:
        return {
            "scope": self.scope,
            "roles": self.roles,
            "unknown_roles": self.unknown_roles,
            "unknown_areas": self.unknown_areas,
            "coverage": [
                {"pack": c.pack, "domain": c.domain, "covered": c.covered, "roles": c.roles,
                 "areas": c.areas, "opener": [r.slug for r in c.opener]}
                for c in self.coverage.values()
            ],
            "gaps": [c.pack for c in self.gaps],
        }


def load_areas() -> List[Area]:
    path = ownership_path()
    if not path:
        return []
    with open(path, newline="", encoding="utf-8") as handle:
        return [Area(r["area"], r["layer"], r["accountable_role"], r["role_id"], r["consulted_ids"])
                for r in csv.DictReader(handle)]


def run(cat: Catalogue, roles: Sequence[str] = (), areas: Sequence[str] = ()) -> Audit:
    all_areas = load_areas()
    by_id = {a.area.upper(): a for a in all_areas}

    unknown_areas = [a for a in areas if a.upper() not in by_id]
    selected_areas = [by_id[a.upper()] for a in areas if a.upper() in by_id]

    if not roles and not areas:
        engaged = [r["role_id"] for r in cat.roles]
        scope = "every role in the directory"
    elif areas and not roles:
        engaged = sorted({a.role_id for a in selected_areas})
        scope = f"{len(selected_areas)} area(s)"
    else:
        engaged = sorted(set(roles) | {a.role_id for a in selected_areas})
        scope = f"{len(roles)} role(s) and {len(selected_areas)} area(s)"

    known = {r["role_id"] for r in cat.roles}
    unknown_roles = [r for r in engaged if r not in known]
    engaged = [r for r in engaged if r in known]

    coverage: Dict[str, Coverage] = {}
    for code in DOMAIN_ORDER:
        pack_rows = cat.pack(code)
        if not pack_rows:
            continue
        coverage[code] = Coverage(code, pack_rows[0].domain, opener=pack_rows[:3])

    for role_id in engaged:
        role = cat.role(role_id)
        if not role:
            continue
        for code in {role["primary_pack"][:-3], role["secondary_pack"][:-3]}:
            cov = coverage.get(code)
            if not cov:
                continue
            if role_id not in cov.roles:
                cov.roles.append(role_id)
                if code == role["primary_pack"][:-3]:
                    # primary ownership outranks adjacency: keep it first
                    cov.roles.sort(key=lambda rid: (cat.role(rid) or {}).get("primary_pack", "").replace("-20", "") != code)

    for area in selected_areas:
        role = cat.role(area.role_id)
        if not role:
            continue
        code = role["primary_pack"][:-3]
        if code in coverage:
            coverage[code].areas.append(area.area)

    return Audit(scope, engaged, selected_areas, coverage, unknown_roles, unknown_areas)


def render_markdown(audit: Audit, cat: Catalogue) -> str:
    verified = cat.verified_on()
    lines = [
        "# Capability coverage audit",
        "",
        f"*Scope: {audit.scope} · {len(audit.roles)} role(s) engaged · catalogue verified {verified}*",
        "",
    ]
    if audit.unknown_roles:
        lines += [f"**Ignored role IDs the directory does not know:** {', '.join(audit.unknown_roles)}", ""]
    if audit.unknown_areas:
        lines += [f"**Ignored area IDs not in the 72-area master:** {', '.join(audit.unknown_areas)}", ""]

    covered = [c for c in audit.coverage.values() if c.covered]
    lines += [
        f"**{len(covered)} of {len(audit.coverage)} domains engaged, {len(audit.gaps)} uncovered.**",
        "",
        "| Domain | Pack | Roles engaged | Opener (first three rows) |",
        "|---|---|---|---|",
    ]
    for code, cov in audit.coverage.items():
        roles = ", ".join(cov.roles[:6]) + ("…" if len(cov.roles) > 6 else "") if cov.roles else "**none**"
        opener = "<br>".join(f"[{r.name}]({r.url})" for r in cov.opener) or "—"
        lines.append(f"| {cov.domain} | `{code}-20` | {roles} | {opener} |")

    if audit.gaps:
        lines += ["", "## Gaps — capability with nobody accountable", ""]
        for cov in audit.gaps:
            lines.append(
                f"- **{cov.domain}** (`{cov.pack}-20`): no engaged role owns this. In the 53-role roster the "
                f"accountable roles are {', '.join(cat.roles_for_domain(cov.pack)) or 'unassigned'}. "
                f"Either engage one, or record the risk in the register.")
        lines += ["", "A gap is not automatically a defect: a single-screen internal tool does not need a "
                      "localisation specialist. It is a decision that should be written down rather than defaulted."]

    engaged_packs = {c.pack for c in covered}
    dupe_rows = [r for r in cat.rows if cat.pack_of(r) in engaged_packs and r.maintenance == "archived"]
    if dupe_rows:
        lines += ["", "## Archived rows inside the engaged packs", ""]
        lines += [f"- `{r.slug}` — archived; the link works, the project is read-only" for r in dupe_rows]

    lines += ["", "---", "",
              "Generated by `skillrouter audit`. It reasons from the ownership matrix, not from your plan: "
              "if an area is missing from your scope, the report will not invent it.", ""]
    return "\n".join(lines)
