"""MCP server over stdio, so a coding agent can ask mid-task.

Protocol: JSON-RPC 2.0, one message per line, newline-delimited (the stdio transport in
MCP 2024-11-05). No dependencies, no network, no writes.

    python3 -m router.mcp_server

Claude Code / any MCP client config:

    {"mcpServers": {"skillrouter": {"command": "python3",
      "args": ["-m", "router.mcp_server"], "cwd": "/path/to/this/repo"}}}
"""
from __future__ import annotations

import json
import sys
from typing import Any, Dict, List

from . import __version__, audit as audit_mod, report as report_mod, search as search_mod
from .data import load

PROTOCOL = "2024-11-05"

TOOLS: List[Dict[str, Any]] = [
    {
        "name": "search_repositories",
        "description": ("Rank the curated directory against a capability question and return the few repositories "
                        "worth opening, with licence, maintenance status and verification date. Use this instead of "
                        "guessing a library, and instead of a web search that returns fifty links."),
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "What you are trying to do, in words."},
                "limit": {"type": "integer", "minimum": 1, "maximum": 20, "default": 5},
                "licence": {"type": "string", "enum": ["any", "permissive"], "default": "any"},
                "agent_only": {"type": "boolean", "default": False,
                               "description": "Only packaged agent skills (SKILL.md and friends)."},
            },
            "required": ["query"],
        },
    },
    {
        "name": "role_pack",
        "description": "The twenty repositories assigned to one of the 53 professional roles, plus its adjacent pack.",
        "inputSchema": {
            "type": "object",
            "properties": {"role_id": {"type": "string", "description": "e.g. C9, A2, L1"},
                           "include_adjacent": {"type": "boolean", "default": False}},
            "required": ["role_id"],
        },
    },
    {
        "name": "capability_audit",
        "description": ("Coverage report for a scope: which of the 13 capability domains are engaged by the roles or "
                        "areas you name, and which are left with nobody accountable."),
        "inputSchema": {
            "type": "object",
            "properties": {"roles": {"type": "array", "items": {"type": "string"}},
                           "areas": {"type": "array", "items": {"type": "string"}}},
        },
    },
    {
        "name": "plan_app",
        "description": ("Turn an app idea into a whole plan: archetype, profile tiers, the mandatory and "
                        "conditional areas with the evidence each needs, gates, roles, risks and the "
                        "questions that must be answered first. Deterministic: same input, same plan."),
        "inputSchema": {
            "type": "object",
            "properties": {
                "idea": {"type": "string", "description": "One sentence: what the app does and who for."},
                "answers": {"type": "object", "additionalProperties": {"type": "string"},
                            "description": "Optional question id → option value, e.g. {\"scale\": \"millions\"}."},
                "format": {"type": "string", "enum": ["summary", "markdown", "json"], "default": "summary"},
            },
            "required": ["idea"],
        },
    },
    {
        "name": "compose_plan",
        "description": ("Write the plan out: the twelve sections a person actually reads — use cases, "
                        "scenarios, flows, business model, logic, data, UX, system, risks, delivery, "
                        "metrics, summary — grounded in the deterministic plan, then the framework behind "
                        "it. Needs PLANNER_AI_* in the environment; without a model it returns the "
                        "framework draft and says so."),
        "inputSchema": {
            "type": "object",
            "properties": {
                "idea": {"type": "string", "description": "One sentence: what the app does and who for."},
                "answers": {"type": "object", "additionalProperties": {"type": "string"}},
                "notes": {"type": "string", "description": "Anything the plan should take into account."},
                "use_model": {"type": "boolean", "default": True},
                "format": {"type": "string", "enum": ["summary", "markdown", "json"], "default": "markdown"},
            },
            "required": ["idea"],
        },
    },
    {
        "name": "review_plan",
        "description": ("Review a saved plan against evidence, using the framework's E/D/O/X rubric: "
                        "which gates open, which are blocked and why. Enforces linkable evidence, dated "
                        "unknowns, no self-signing after G2, and expiring waivers."),
        "inputSchema": {
            "type": "object",
            "properties": {
                "plan": {"type": "object", "description": "A plan object as returned by plan_app (format=json)."},
                "register": {"type": "object", "description": "Evidence register: {items: {'G0/Problem': {...}}, gates, waivers}."},
                "today": {"type": "string", "description": "Review as of this date (YYYY-MM-DD)."},
                "format": {"type": "string", "enum": ["summary", "markdown", "json"], "default": "summary"},
            },
            "required": ["plan"],
        },
    },
    {
        "name": "diff_plans",
        "description": "Exactly what changed between two plans: tiers, scope in and out, questions resolved, ownership.",
        "inputSchema": {
            "type": "object",
            "properties": {"old": {"type": "object"}, "new": {"type": "object"},
                           "format": {"type": "string", "enum": ["markdown", "json"], "default": "markdown"}},
            "required": ["old", "new"],
        },
    },
    {
        "name": "catalogue_status",
        "description": "How fresh and how complete the catalogue is: row counts, verification date, gaps in the data.",
        "inputSchema": {"type": "object", "properties": {}},
    },
]


def _content(text: str) -> Dict[str, Any]:
    return {"content": [{"type": "text", "text": text}], "isError": False}


def call_tool(name: str, args: Dict[str, Any]) -> Dict[str, Any]:
    cat = load()
    if name == "search_repositories":
        hits = search_mod.search(cat, args.get("query", ""), limit=int(args.get("limit", 5)),
                                 licence=args.get("licence", "any"),
                                 agent_only=bool(args.get("agent_only", False)))
        payload = {"verified": cat.verified_on(), "results": [h.as_dict() for h in hits]}
        if not hits:
            # Always valid JSON: an agent should never have to guess the response shape.
            payload["empty"] = (f"No row in the directory answers {args.get('query')!r}. That is a real answer: "
                                "the corpus is a curated 267 rows, not the ecosystem. Fall back to your own "
                                "knowledge and say that the catalogue had no answer.")
        payload["note"] = ("A listing is not an endorsement: nothing here was executed. "
                           "Read the licence before copying code.")
        return _content(json.dumps(payload, indent=2))
    if name == "role_pack":
        rows = cat.role_rows(args["role_id"], include_adjacent=bool(args.get("include_adjacent")))
        role = cat.role(args["role_id"])
        if not role:
            return {"content": [{"type": "text", "text": f"unknown role_id {args['role_id']!r}; try A1, B4, C9, L1"}],
                    "isError": True}
        return _content(json.dumps({"role": role, "repositories": [r.slug for r in rows],
                                    "verified": cat.verified_on()}, indent=2))
    if name == "capability_audit":
        result = audit_mod.run(cat, args.get("roles", []), args.get("areas", []))
        return _content(json.dumps(result.as_dict(), indent=2))
    if name == "plan_app":
        return _plan_app(args)
    if name == "compose_plan":
        return _compose_plan(args)
    if name == "review_plan":
        return _review_plan(args)
    if name == "diff_plans":
        return _diff_plans(args)
    if name == "catalogue_status":
        return _content(json.dumps({"rows": len(cat.rows),
                                    "unique": len({r.slug for r in cat.rows}),
                                    "packs": len(cat.packs()), "roles": len(cat.roles),
                                    "assignments": len(cat.matrix),
                                    "verified": cat.verified_on(), "data": cat.base}, indent=2))
    return {"content": [{"type": "text", "text": f"unknown tool {name!r}"}], "isError": True}


def _plan_app(args: Dict[str, Any]) -> Dict[str, Any]:
    from planner.engine import Planner
    from planner.render import render, summary

    idea = str(args.get("idea", "")).strip()
    if len(idea.split()) < 3:
        return {"content": [{"type": "text", "text": "idea needs a sentence: what it does and who for"}],
                "isError": True}
    planner = Planner()
    try:
        result = planner.plan(idea, dict(args.get("answers") or {}))
    except ValueError as error:
        return {"content": [{"type": "text", "text": str(error)}], "isError": True}

    fmt = args.get("format", "summary")
    if fmt == "markdown":
        document = render(result, planner.areas)
        cap = 24000
        if len(document) > cap:
            document = document[:cap] + "\n\n[plan truncated — raise the limit by asking for format=json]"
        return _content(document)
    if fmt == "json":
        return _content(json.dumps(result, indent=2))
    digest = {
        "summary": summary(result),
        "archetype": {"name": result["archetype"]["name"], "family": result["archetype"]["family"],
                      "confidence": result["archetype"]["confidence"]},
        "assumed_answers": result["inferred"],
        "counts": result["counts"],
        "focus_areas": result["focus"],
        "conditional": {area: why for area, why in list(result["conditional"].items())},
        "coverage_gaps": result["coverage"]["gaps"],
        "risks": result["risks"][:5],
        "unknowns": [u["question"] for u in result["unknowns"]],
        "first_actions": result["actions"][:6],
        "note": ("This is a plan skeleton with evidence requirements, not a market opinion. Answer the "
                 "unknowns and re-call with answers to sharpen it. Ask for format=markdown for the "
                 "full document."),
    }
    return _content(json.dumps(digest, indent=2))


def _compose_plan(args: Dict[str, Any]) -> Dict[str, Any]:
    from planner.ai import Model
    from planner.compose import SECTIONS, compose, render_document
    from planner.engine import Planner

    idea = str(args.get("idea", "")).strip()
    if len(idea.split()) < 3:
        return {"content": [{"type": "text", "text": "idea needs a sentence: what it does and who for"}],
                "isError": True}
    planner = Planner()
    try:
        plan = planner.plan(idea, dict(args.get("answers") or {}))
    except ValueError as error:
        return {"content": [{"type": "text", "text": str(error)}], "isError": True}

    model = Model.from_env() if args.get("use_model", True) else None
    composed = compose(plan["idea"], plan, planner.areas, model, str(args.get("notes") or ""))
    fmt = args.get("format", "markdown")

    if fmt == "json":
        return _content(json.dumps({"sections": composed["sections"], "meta": composed["meta"]}, indent=2))

    if fmt == "markdown":
        document = render_document(plan, composed["sections"], composed["meta"], planner.areas)
        cap = 24000
        if len(document) > cap:
            document = document[:cap] + "\n\n[plan truncated — ask for format=json for the whole object]"
        return _content(document)

    meta = composed["meta"]
    written = {}
    for key in SECTIONS:
        value = composed["sections"].get(key)
        if not value:
            continue
        written[key] = len(value)
    digest = {
        "source": meta["source"],
        "model": meta.get("model") or None,
        "degraded": meta.get("degraded", False),
        "warnings": meta.get("warnings", []),
        "sections": written,
        "title": (composed["sections"].get("summary") or {}).get("title", ""),
        "note": ("A framework draft: no model is configured, so these sections were written from the "
                 "plan's own evidence requirements. Set PLANNER_AI_PROVIDER and PLANNER_AI_KEY, or ask "
                 "for format=markdown for the whole document.") if meta["source"] == "framework" else
                "Written by the configured model, inside the deterministic plan.",
    }
    return _content(json.dumps(digest, indent=2))


def _review_plan(args: Dict[str, Any]) -> Dict[str, Any]:
    from planner.review import render_review, review

    plan = args.get("plan")
    if not isinstance(plan, dict) or "gates" not in plan:
        return {"content": [{"type": "text", "text": "plan must be a plan object with gates"}], "isError": True}
    result = review(plan, args.get("register") or {}, today=args.get("today"))
    if args.get("format", "summary") == "markdown":
        return _content(render_review(result))
    return _content(json.dumps(result if args.get("format") == "json" else {
        "summary": result["summary"], "blockers": result["blockers"][:12], "notes": result["notes"]}, indent=2))


def _diff_plans(args: Dict[str, Any]) -> Dict[str, Any]:
    from planner.diff import diff, render_diff
    from planner.engine import Planner

    old, new = args.get("old"), args.get("new")
    if not isinstance(old, dict) or not isinstance(new, dict):
        return {"content": [{"type": "text", "text": "old and new must be plan objects"}], "isError": True}
    result = diff(old, new)
    if args.get("format", "markdown") == "json":
        return _content(json.dumps(result, indent=2))
    return _content(render_diff(result, Planner().areas))


def handle(request: Dict[str, Any]) -> Dict[str, Any] | None:
    method = request.get("method")
    rid = request.get("id")
    if method == "initialize":
        return {"jsonrpc": "2.0", "id": rid, "result": {
            "protocolVersion": PROTOCOL,
            "capabilities": {"tools": {"listChanged": False}},
            "serverInfo": {"name": "skillrouter", "version": __version__}}}
    if method in ("notifications/initialized", "initialized"):
        return None
    if method == "ping":
        return {"jsonrpc": "2.0", "id": rid, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": rid, "result": {"tools": TOOLS}}
    if method == "tools/call":
        params = request.get("params", {})
        try:
            result = call_tool(params.get("name", ""), params.get("arguments", {}) or {})
        except Exception as exc:  # never kill the server on one bad call
            result = {"content": [{"type": "text", "text": f"error: {exc}"}], "isError": True}
        return {"jsonrpc": "2.0", "id": rid, "result": result}
    if method == "resources/list":
        return {"jsonrpc": "2.0", "id": rid, "result": {"resources": []}}
    if method == "prompts/list":
        return {"jsonrpc": "2.0", "id": rid, "result": {"prompts": []}}
    if rid is None:
        return None
    return {"jsonrpc": "2.0", "id": rid,
            "error": {"code": -32601, "message": f"method not found: {method}"}}


def main() -> int:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            request = json.loads(line)
        except json.JSONDecodeError:
            print(json.dumps({"jsonrpc": "2.0", "id": None,
                              "error": {"code": -32700, "message": "parse error"}}), flush=True)
            continue
        response = handle(request)
        if response is not None:
            print(json.dumps(response), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
