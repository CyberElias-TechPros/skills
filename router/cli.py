"""Command line for the directory.

    skillrouter ask "wcag evidence for procurement"
    skillrouter role C9 --adjacent
    skillrouter pack SEC
    skillrouter audit --roles A2,C1,C9
    skillrouter report --write
    skillrouter doctor
"""
from __future__ import annotations

import argparse
import json
import sys
from typing import List

from . import __version__, audit as audit_mod, report as report_mod, search as search_mod
from .data import Catalogue, load


def _cat() -> Catalogue:
    return load()


def cmd_ask(args) -> int:
    cat = _cat()
    hits = search_mod.search(cat, args.query, limit=args.number, licence=args.licence,
                             agent_only=args.agent_only, active_only=args.active)
    if args.json:
        print(json.dumps([h.as_dict() for h in hits], indent=2))
    else:
        print(search_mod.render_text(hits, args.query, cat.verified_on()))
    return 0


def cmd_role(args) -> int:
    cat = _cat()
    role = cat.role(args.role_id)
    if not role:
        print(f"No role {args.role_id}. Try `skillrouter roles`.", file=sys.stderr)
        return 2
    rows = cat.role_rows(args.role_id, include_adjacent=args.adjacent)
    if args.json:
        print(json.dumps({"role": role, "rows": [r.__dict__ | {"slug": r.slug} for r in rows]}, indent=2))
        return 0
    print(f"{role['role_id']} {role['role']} — {role['family']}")
    print(f"pack: {role['primary_pack']} ({role['primary_domain']})"
          + (f" + adjacent {role['secondary_pack']} ({role['secondary_domain']})" if args.adjacent else ""))
    print()
    for i, row in enumerate(rows, 1):
        print(f"{i:2}. {row.slug:44} {search_mod.explain(search_mod.Hit(row, 0))}")
        print(f"    {row.url}")
    if not args.adjacent:
        print(f"\nAdd --adjacent for the {role['secondary_domain']} pack at the boundary.")
    print(f"\nCatalogue verified {cat.verified_on()}. A listing is not an endorsement.")
    return 0


def cmd_pack(args) -> int:
    cat = _cat()
    rows = cat.pack(args.code)
    if not rows:
        print(f"No pack {args.code}. Packs: {', '.join(cat.packs())}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps([r.__dict__ | {"slug": r.slug} for r in rows], indent=2))
        return 0
    print(f"{args.code.upper().replace('-20','')}-20 — {rows[0].domain} — {len(rows)} rows\n")
    for i, row in enumerate(rows, 1):
        print(f"{i:2}. {row.slug:44} {search_mod.explain(search_mod.Hit(row, 0))}")
    print(f"\nRoles drawing on this pack: {' '.join(cat.roles_for_domain(cat.pack_of(rows[0])))}")
    return 0


def cmd_packs(args) -> int:
    cat = _cat()
    for code in cat.packs():
        rows = cat.pack(code)
        print(f"{code + '-20':12} {rows[0].domain:34} {len(rows):2} rows")
    return 0


def cmd_roles(args) -> int:
    cat = _cat()
    family = None
    for r in cat.roles:
        if r["family"] != family:
            family = r["family"]
            print(f"\n{family}")
        print(f"  {r['role_id']:4} {r['role']:32} {r['primary_pack']:10} → {r['secondary_pack']}")
    return 0


def cmd_audit(args) -> int:
    cat = _cat()
    roles = [r for r in (args.roles or "").replace(" ", "").split(",") if r]
    areas = [a for a in (args.areas or "").replace(" ", "").split(",") if a]
    result = audit_mod.run(cat, roles, areas)
    text = json.dumps(result.as_dict(), indent=2) if args.json else audit_mod.render_markdown(result, cat)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as handle:
            handle.write(text if not args.json else audit_mod.render_markdown(result, cat))
        print(f"wrote {args.out}")
    else:
        print(text)
    return 0


def cmd_report(args) -> int:
    cat = _cat()
    if args.write:
        print(f"wrote {report_mod.write_report(cat)}")
        return 0
    print(report_mod.render(cat))
    return 0


def cmd_doctor(args) -> int:
    cat = _cat()
    print(f"data: {cat.base}")
    print(f"rows: {len(cat.rows)}  unique: {len({r.slug for r in cat.rows})}")
    print(f"packs: {len(cat.packs())}  roles: {len(cat.roles)}  assignments: {len(cat.matrix)}")
    print(f"verified: {cat.verified_on()}")
    problems = []
    if len(cat.rows) != 280:
        problems.append(f"expected 280 slots, found {len(cat.rows)}")
    if len(cat.roles) != 53:
        problems.append(f"expected 53 roles, found {len(cat.roles)}")
    if len(cat.matrix) != 1060:
        problems.append(f"expected 1060 assignments, found {len(cat.matrix)}")
    if not cat.verification:
        problems.append("verification.csv missing: licences and dates cannot be checked")
    missing = [r.slug for r in cat.rows if r.slug not in cat.verification]
    if missing:
        problems.append(f"{len(missing)} rows have no verification record")
    if not audit_mod.ownership_path():
        problems.append("app-planning/roles/ownership.csv not found: audit will run without areas")
    print("status: " + ("ok" if not problems else "problems found"))
    for p in problems:
        print(f"  - {p}")
    return 0 if not problems else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="skillrouter",
        description="Ask the GitHub skills directory a question and get dated answers.")
    parser.add_argument("--version", action="version", version=f"skillrouter {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("ask", help="rank repositories against a question")
    p.add_argument("query")
    p.add_argument("-n", "--number", type=int, default=5)
    p.add_argument("--licence", choices=["any", "permissive"], default="any")
    p.add_argument("--agent-only", action="store_true", help="only packaged agent skills")
    p.add_argument("--active", action="store_true", help="only repositories pushed in the last two years")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_ask)

    p = sub.add_parser("role", help="the 20-repository pack for a role")
    p.add_argument("role_id")
    p.add_argument("--adjacent", action="store_true")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_role)

    p = sub.add_parser("pack", help="the 20 rows of one capability pack")
    p.add_argument("code")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_pack)

    p = sub.add_parser("packs", help="list the packs")
    p.set_defaults(func=cmd_packs)

    p = sub.add_parser("roles", help="list the 53 roles")
    p.set_defaults(func=cmd_roles)

    p = sub.add_parser("audit", help="capability coverage for a scope")
    p.add_argument("--roles", help="comma-separated role IDs, e.g. A2,C1,C9")
    p.add_argument("--areas", help="comma-separated area IDs from the 72-area master, e.g. S1,D3")
    p.add_argument("--out", help="write the report to a file")
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_audit)

    p = sub.add_parser("report", help="state of the corpus, with drift against the last snapshot")
    p.add_argument("--write", action="store_true", help="write a dated report and snapshot")
    p.set_defaults(func=cmd_report)

    p = sub.add_parser("doctor", help="check the data the router reads")
    p.set_defaults(func=cmd_doctor)
    return parser


def main(argv: List[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return args.func(args)
    except FileNotFoundError as exc:
        print(f"skillrouter: {exc}", file=sys.stderr)
        return 3


if __name__ == "__main__":
    raise SystemExit(main())
