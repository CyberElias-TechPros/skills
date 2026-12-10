"""Load the directory's data for querying.

One rule: the router never invents a fact. Everything it answers comes from the CSV
files that `directory/verify.py` and `directory/build.py` produced, or it says it does
not know.
"""
from __future__ import annotations

import csv
import os
import sys
from dataclasses import dataclass
from functools import lru_cache
from typing import Dict, List, Optional

PACKAGE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(PACKAGE)


def _first_existing(*candidates: str) -> Optional[str]:
    for path in candidates:
        if path and os.path.isfile(path):
            return path
    return None


def data_dir() -> str:
    """Where the catalogue lives.

    Order: $SKILLROUTER_DATA, the packaged copy, then the repository checkout.
    """
    env = os.environ.get("SKILLROUTER_DATA")
    if env and os.path.isdir(env):
        return env
    # A checkout is always fresher than the packaged copy: prefer it.
    checkout = os.path.join(REPO, "directory")
    if os.path.isfile(os.path.join(checkout, "registry.csv")):
        return checkout
    packaged = os.path.join(PACKAGE, "data")
    if os.path.isfile(os.path.join(packaged, "registry.csv")):
        return packaged
    raise FileNotFoundError(
        "No catalogue found. Set SKILLROUTER_DATA to a directory containing registry.csv, "
        "or run from a checkout of this repository."
    )


def _read(path: str) -> List[Dict[str, str]]:
    with open(path, newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


@dataclass(frozen=True)
class Row:
    url: str
    name: str
    domain: str
    role_ids: str
    resource_type: str
    licence: str
    last_verified: str
    maintenance: str
    security: str
    quality: int
    skill_files: str
    pack: str = ""

    @property
    def slug(self) -> str:
        return self.url.split("github.com/", 1)[-1]

    @property
    def permissive(self) -> bool:
        text = self.licence.lower()
        return any(token in text for token in ("mit", "apache", "bsd", "isc", "cc0", "mpl-2.0", "unlicense"))

    @property
    def copyleft(self) -> bool:
        text = self.licence.lower()
        return any(token in text for token in ("gpl", "agpl", "mpl", "epl", "sspl", "busl"))

    @property
    def unlicensed(self) -> bool:
        return self.licence.lower() in ("none detected", "none", "", "—")


class Catalogue:
    """Every query the router answers, over one loaded snapshot of the CSV files."""

    def __init__(self, directory: Optional[str] = None):
        base = directory or data_dir()
        self.base = base
        reg = _first_existing(os.path.join(base, "registry.csv"), os.path.join(base, "data", "registry.csv"))
        if not reg:
            raise FileNotFoundError(f"registry.csv not found under {base}")
        base = os.path.dirname(reg)
        self.rows: List[Row] = [
            Row(url=r["url"], name=r["name"], domain=r["domain"], role_ids=r["role_ids"],
                resource_type=r["resource_type"], licence=r["licence"],
                last_verified=r["last_verified"], maintenance=r["maintenance_status"],
                security=r["security_assessment"], quality=int(r["quality_score"] or 0),
                skill_files=r.get("skill_files", ""))
            for r in _read(reg)
        ]
        roles_path = _first_existing(os.path.join(base, "roles", "roles.csv"), os.path.join(base, "roles.csv"))
        self.roles: List[Dict[str, str]] = _read(roles_path) if roles_path else []
        matrix = _first_existing(os.path.join(base, "roles", "assignment-matrix.csv"),
                                 os.path.join(base, "assignment-matrix.csv"))
        self.matrix: List[Dict[str, str]] = _read(matrix) if matrix else []
        ver = _first_existing(os.path.join(base, "verification.csv"))
        self.verification: Dict[str, Dict[str, str]] = {r["repo"]: r for r in _read(ver)} if ver else {}
        self._by_pack: Dict[str, List[Row]] = {}
        for row in self.rows:
            code = self.pack_of(row)
            object.__setattr__(row, "pack", code)  # frozen dataclass, assigned once at load
            self._by_pack.setdefault(code, []).append(row)

    # ---------------------------------------------------------------- packs
    PACK_CODES = {
        "Product discovery": "PD", "AI/ML engineering": "AI", "UX/UI design": "UX",
        "Security": "SEC", "Accessibility": "A11Y", "Privacy, legal and compliance": "PRIV",
        "Frontend engineering": "FE", "Testing and QA": "QA", "Backend and APIs": "BE",
        "DevOps and SRE": "SRE", "Data and analytics": "DATA", "Marketing and growth": "GROWTH",
        "Customer support and writing": "SUPPORT", "Agent skills (Part III)": "AGENT",
    }

    def pack_of(self, row: Row) -> str:
        return self.PACK_CODES.get(row.domain, row.domain[:4].upper())

    def pack(self, code: str) -> List[Row]:
        code = code.upper().replace("-20", "")
        return self._by_pack.get(code, [])

    def packs(self) -> List[str]:
        return sorted(self._by_pack, key=lambda c: list(self.PACK_CODES.values()).index(c)
                      if c in self.PACK_CODES.values() else 99)

    # ---------------------------------------------------------------- roles
    def role(self, role_id: str) -> Optional[Dict[str, str]]:
        role_id = role_id.strip().upper()
        return next((r for r in self.roles if r["role_id"] == role_id), None)

    def role_rows(self, role_id: str, include_adjacent: bool = False) -> List[Row]:
        role = self.role(role_id)
        if not role:
            return []
        codes = [role["primary_pack"].replace("-20", "")]
        if include_adjacent:
            codes.append(role["secondary_pack"].replace("-20", ""))
        seen, out = set(), []
        for code in codes:
            for row in self.pack(code):
                if row.url not in seen:
                    seen.add(row.url)
                    out.append(row)
        return out

    def roles_for_domain(self, code: str) -> List[str]:
        code = code.upper().replace("-20", "")
        return [r["role_id"] for r in self.roles
                if code in (r["primary_pack"].replace("-20", ""), r["secondary_pack"].replace("-20", ""))]

    # ---------------------------------------------------------------- verification
    def verified_on(self) -> str:
        dates = {r.last_verified for r in self.rows if r.last_verified}
        return sorted(dates)[-1] if dates else "unknown"


@lru_cache(maxsize=1)
def load() -> Catalogue:
    return Catalogue()


def warn(message: str) -> None:
    print(f"warning: {message}", file=sys.stderr)
