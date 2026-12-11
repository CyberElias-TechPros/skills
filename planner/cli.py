"""Command line for the app planner.

    python3 -m planner "a marketplace where farmers sell to restaurants"
    python3 -m planner questions
    python3 -m planner plan "idea" --set scale=hundred_thousands --md plan.md --json plan.json
    python3 -m planner explain R4 --idea "clinical records for a clinic"
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from typing import Dict, List

from planner import VERSION
from planner.diff import diff, render_diff
from planner.engine import Planner
from planner.render import render, summary
from planner.review import register_template, render_review, review


def _load_answers(planner: Planner, path: str | None, pairs: List[str]) -> Dict[str, str]:
    answers: Dict[str, str] = {}
    if path:
        with open(path, encoding="utf-8") as handle:
            loaded = json.load(handle)
        if not isinstance(loaded, dict):
            raise SystemExit(f"{path}: expected an object of question id → answer value")
        answers.update({str(k): str(v) for k, v in loaded.items()})
    for pair in pairs or []:
        if "=" not in pair:
            raise SystemExit(f"--set expects question=answer, got {pair!r}")
        key, value = pair.split("=", 1)
        answers[key.strip()] = value.strip()
    _validate(planner, answers)
    return answers


def _validate(planner: Planner, answers: Dict[str, str]) -> None:
    known = {q["id"]: q for q in planner.questions}
    problems = []
    for key, value in answers.items():
        question = known.get(key)
        if not question:
            problems.append(f"unknown question {key!r} (run: python3 -m planner questions)")
            continue
        allowed = [option["value"] for option in question["options"]]
        if value not in allowed:
            problems.append(f"{key}={value!r} is not an option; choose one of {', '.join(allowed)}")
    if problems:
        raise SystemExit("\n".join(problems))


def _read_json(path: str) -> dict:
    with open(path, encoding="utf-8") as handle:
        data = json.load(handle)
    if not isinstance(data, dict):
        raise SystemExit(f"{path}: expected a JSON object")
    return data


def _write(path: str, text: str) -> None:
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)


def _command_questions(planner: Planner, idea: str) -> int:
    inferred = planner.infer(idea) if idea else {}
    for question in planner.questions:
        core = "core" if question.get("core") else "    "
        print(f"[{question['id']:18}] {core}  {question['text']}")
        options = ", ".join(option["value"] for option in question["options"])
        print(f"{'':22}options: {options}")
        if question["id"] in inferred:
            print(f"{'':22}inferred from the idea: {inferred[question['id']]['value']} "
                  f"(“{inferred[question['id']]['evidence']}”)")
        print()
    return 0


def _command_classify(planner: Planner, idea: str) -> int:
    candidates = planner.classify(idea)
    if not candidates:
        print("No archetype matched.")
        return 1
    for candidate in candidates:
        archetype = candidate["archetype"]
        print(f"{candidate['score']:3}  {archetype['name']:40} {archetype['family']}")
        print(f"      matched: {', '.join(candidate['matched'])}")
    return 0


def _command_explain(planner: Planner, idea: str, answers: Dict[str, str], area_id: str) -> int:
    result = planner.plan(idea, answers)
    area = planner.areas.get(area_id)
    if not area:
        raise SystemExit(f"no area {area_id}; areas are S1–S12, T1–T14, R1–R13, O1–O13, D1–D9, P1–P11")
    state = result["area_states"][area_id]
    print(f"{area_id} {area['title']}  →  {state.upper()}")
    print(f"layer {area['layer']} · accountable: {area.get('roleLabel')}")
    print(f"evidence: {area.get('evidence')}")
    print(f"acceptance: {area.get('acceptance')}")
    print(f"if it is skipped: {area.get('risks')}")
    if area_id in result["reasons"]:
        print("why it applies:")
        for reason in result["reasons"][area_id]:
            print(f"  - {reason}")
    if area_id in result["conditional"]:
        print("fires only when:")
        for reason in result["conditional"][area_id]:
            print(f"  - {reason}")
    return 0


def _command_export(args, planner) -> int:
    from planner import issues as issue_export
    from planner import stack as stack_export

    data = _read_json(args.plan)
    payload: dict = {}
    chunks: list = []
    if args.issues:
        items = issue_export.issues(data, planner.areas, plan_id=os.path.basename(args.plan),
                                    include_unknowns=args.unknowns)
        payload["issues"] = items
        chunks.append({"json": issue_export.render_json(items),
                       "csv": issue_export.render_csv(items),
                       "md": issue_export.render_markdown(items, data)}[args.issues])
    if args.stack:
        report = stack_export.recommend(data, planner.areas, permissive_only=args.permissive)
        payload["stack"] = report
        chunks.append(stack_export.render_markdown(report))
    if not chunks:
        raise SystemExit("nothing to export: pass --issues json|csv|md and/or --stack")
    text = "\n".join(chunks)
    if args.out:
        _write(args.out, text if text.endswith("\n") else text + "\n")
        print(f"written to {args.out} ({len(text.splitlines())} lines)")
    else:
        sys.stdout.write(text if text.endswith("\n") else text + "\n")
    if args.json_path:
        _write(args.json_path, json.dumps(payload, indent=2, ensure_ascii=False) + "\n")
    return 0


def _command_skills(args, planner) -> int:
    from planner import skills as atlas

    if args.plan:
        data = atlas.for_plan(_read_json(args.plan), planner.areas)
    elif args.background and args.goal:
        known = [item for item in (args.known or "").split(",") if item.strip()]
        try:
            data = atlas.plan_for(args.background, args.goal, args.hours, language=args.language, known=known)
        except ValueError as error:
            raise SystemExit(str(error)) from None
    else:
        rows = atlas.catalogue()
        print(f"{len(rows)} skills · {sum(len(row['repositories']) for row in rows)} repositories · "
              f"verified {atlas.verified_on()}")
        for row in rows:
            print(f"  {row['id']:22} {row['tier']} {row['hours']:3}h {len(row['repositories']):2} repos  {row['name']}")
        print("\nGive --background and --goal for a path, or --plan plan.json for what a plan needs.")
        return 0
    markdown = atlas.render_markdown(data)
    if args.md:
        _write(args.md, markdown)
        print(f"written to {args.md}")
    else:
        sys.stdout.write(markdown)
    if args.json_path:
        _write(args.json_path, json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    return 0


def _command_compliance(args) -> int:
    from planner.compliance import pack

    plan = _read_json(args.plan)
    composed = None
    if args.composed:
        data = _read_json(args.composed)
        composed = data.get("composed") or data
    from planner.engine import Planner
    result = pack(plan, composed, today=args.today, areas=Planner().areas)
    if args.dir:
        os.makedirs(args.dir, exist_ok=True)
        for document in result["documents"]:
            _write(os.path.join(args.dir, document["filename"]), document["markdown"])
        _write(os.path.join(args.dir, "README.md"), result["index"])
        print(f"written {len(result['documents']) + 1} files to {args.dir}")
    else:
        sys.stdout.write(result["index"])
    if args.json_path:
        _write(args.json_path, json.dumps({key: result[key] for key in ("idea", "generated_on", "caveat", "missing")},
                                          indent=2) + "\n")
    return 0


def _command_digest(args, planner) -> int:
    from planner.digest import digest as build_digest, render_markdown

    plan = _read_json(args.plan)
    register = _read_json(args.register) if args.register else {}
    previous = _read_json(args.previous) if args.previous else None
    data = build_digest(plan, register, today=args.today, previous=previous, areas=planner.areas)
    markdown = render_markdown(data)
    if args.json_path:
        _write(args.json_path, json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    if args.md:
        _write(args.md, markdown)
        print(f"written to {args.md}")
    else:
        sys.stdout.write(markdown)
    return 0


def _command_gate(args) -> int:
    from planner.review import render_review, review

    data = _read_json(args.plan)
    register = _read_json(args.register) if args.register else {}
    result = review(data, register, today=args.today)
    required = [name.strip().upper() for name in args.require.split(",") if name.strip()]
    known = {gate["id"] for gate in result["gates"]}
    unknown = [name for name in required if name not in known]
    if unknown:
        raise SystemExit(f"no such gate(s): {', '.join(unknown)}; this plan has {', '.join(sorted(known))}")

    opened = {gate["id"]: gate.get("verdict") in ("open", "pass") for gate in result["gates"]}
    blocked = [name for name in required if not opened.get(name)]
    if args.json_path:
        _write(args.json_path, json.dumps(result, indent=2) + "\n")
    markdown = render_review(result)
    if args.md:
        _write(args.md, markdown + "\n")
    else:
        sys.stdout.write(markdown + "\n")
    if blocked:
        for name in blocked:
            gate = next(gate for gate in result["gates"] if gate["id"] == name)
            reasons = gate.get("reasons") or []
            print(f"gate {name} is not open: " + "; ".join(str(reason) for reason in reasons[:3]),
                  file=sys.stderr)
        print(f"refusing: {', '.join(blocked)} not open", file=sys.stderr)
        return 1
    print(f"gates open: {', '.join(required)}")
    return 0


def _command_ai(args) -> int:
    """The question an operator actually asks: will this machine write the plan, or fall back?"""
    from planner import ai

    report: dict = {"configured": {}, "models": [], "probes": [], "verdict": ""}
    try:
        config = ai.env_config()
    except ai.ModelError as error:
        config = {"provider": "none", "names": [], "base": "", "key": "", "timeout": 120, "auto": False}
        report["error"] = str(error)
    report["configured"] = {"provider": config["provider"], "models": config["names"],
                            "auto": config.get("auto", False),
                            "base_url": config["base"], "key": "set" if config["key"] else "none",
                            "timeout": config["timeout"]}

    if config["provider"] == "none":
        report["verdict"] = ("no model is configured: the planner will write framework drafts, and say so. "
                             "Set PLANNER_AI_BASE_URL and PLANNER_AI_MODEL (or PLANNER_AI_KEY).")
        if args.json_path:
            _write(args.json_path, json.dumps(report, indent=2) + "\n")
        else:
            print(_ai_text(report, args))
        return 0

    seed = ai.Model(provider=config["provider"], name="", key=config["key"],
                    base_url=config["base"], timeout=config["timeout"])
    if args.models or args.probe:
        try:
            report["models"] = ai.list_models(seed)
        except ai.ModelError as error:
            report["models_error"] = str(error)

    if args.probe:
        names = [name for name in config["names"]] or report["models"]
        for name in names[: max(1, args.probe_limit)]:
            candidate = ai.Model(provider=seed.provider, name=name, key=seed.key,
                                 base_url=seed.base_url, timeout=seed.timeout)
            report["probes"].append(ai.probe(candidate))
        working = [probe["model"] for probe in report["probes"] if probe["ok"]]
        report["verdict"] = (f"{working[0]} answers; put it first in PLANNER_AI_MODEL."
                             if working else "none of the probed models answered: set PLANNER_AI_MODEL to "
                             "one that does, or run `planner ai --models` to see what the endpoint offers.")
    else:
        report["verdict"] = (f"{len(config['names']) or 'auto'} model(s) configured; "
                             f"{'sections are written one at a time' if ai.sectioned(ai.load()) else 'one request writes all twelve sections'}. "
                             "Run `planner ai --probe` to see whether they answer.")
    if args.json_path:
        _write(args.json_path, json.dumps(report, indent=2) + "\n")
        print(f"model report written to {args.json_path}")
    else:
        print(_ai_text(report, args))
    return 0 if not args.probe or any(probe["ok"] for probe in report["probes"]) else 1


def _ai_text(report: dict, args) -> str:
    lines = ["configured:"]
    for key, value in report["configured"].items():
        lines.append(f"  {key:<10} {value}")
    if report.get("error"):
        lines.append(f"  problem    {report['error']}")
    if report.get("models_error"):
        lines.append(f"  models     {report['models_error']}")
    if report["models"]:
        lines.append("models the endpoint offers:")
        for name in report["models"][:40]:
            lines.append(f"  · {name}")
        if len(report["models"]) > 40:
            lines.append(f"  … {len(report['models']) - 40} more")
    for probe in report["probes"]:
        state = "answers" if probe["ok"] else "fails"
        detail = probe.get("reply") or probe.get("error") or ""
        lines.append(f"  {probe['model']:<28} {state:<8} {probe['seconds']}s  {detail[:90]}")
    lines += ["", f"verdict: {report['verdict']}"]
    return "\n".join(lines)


def main(argv: List[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="planner", description="Turn an app idea into a whole plan.")
    parser.add_argument("--version", action="version", version=f"app planner {VERSION}")
    sub = parser.add_subparsers(dest="command")

    def add_plan_flags(target):
        target.add_argument("idea", help="one sentence describing the app")
        target.add_argument("--answers", help="JSON file of question id → answer value")
        target.add_argument("--set", action="append", metavar="Q=V", help="answer one question inline")
        target.add_argument("--md", help="write the Markdown plan here (default: stdout)")
        target.add_argument("--json", dest="json_path", help="write the plan data here")
        target.add_argument("--quiet", action="store_true", help="print only the one-line summary")

    default = sub.add_parser("plan", help="plan an app idea")
    add_plan_flags(default)
    questions = sub.add_parser("questions", help="list the questions and what the idea implies")
    questions.add_argument("idea", nargs="?", default="")
    classify = sub.add_parser("classify", help="show which archetypes the wording matches")
    classify.add_argument("idea")
    explain = sub.add_parser("explain", help="why one area is in scope, conditional or deferred")
    explain.add_argument("area")
    explain.add_argument("idea")
    explain.add_argument("--answers")
    explain.add_argument("--set", action="append", metavar="Q=V")
    review_parser = sub.add_parser("review", help="review a saved plan against evidence")
    review_parser.add_argument("plan", help="plan JSON written by `planner plan --json`")
    review_parser.add_argument("--register", help="evidence register JSON")
    review_parser.add_argument("--template", action="store_true",
                               help="print an empty register for this plan and exit")
    review_parser.add_argument("--today", help="review as of this date (YYYY-MM-DD), for reproducibility")
    review_parser.add_argument("--md", help="write the review here (default: stdout)")
    review_parser.add_argument("--json", dest="json_path", help="write the review data here")

    diff_parser = sub.add_parser("diff", help="what changed between two saved plans")
    diff_parser.add_argument("old", help="earlier plan JSON")
    diff_parser.add_argument("new", help="later plan JSON")
    diff_parser.add_argument("--md", help="write the diff here (default: stdout)")
    diff_parser.add_argument("--json", dest="json_path", help="write the diff data here")

    export_parser = sub.add_parser("export", help="turn a saved plan into work: issues, stack, variants")
    export_parser.add_argument("plan", help="plan JSON written by `planner plan --json`")
    export_parser.add_argument("--issues", choices=["json", "csv", "md"], help="one issue per area")
    export_parser.add_argument("--unknowns", action="store_true",
                               help="include the unanswered questions as issues")
    export_parser.add_argument("--stack", action="store_true",
                               help="roles with the catalogue's resources and licences")
    export_parser.add_argument("--permissive", action="store_true", help="only permissively licensed rows")
    export_parser.add_argument("--out", help="write here (default: stdout)")
    export_parser.add_argument("--json", dest="json_path", help="raw JSON of whatever was exported")

    gate_parser = sub.add_parser("gate", help="fail the build when a gate has no evidence")
    gate_parser.add_argument("plan", help="plan JSON written by `planner plan --json`")
    gate_parser.add_argument("--register", help="evidence register JSON")
    gate_parser.add_argument("--require", default="G0",
                             help="comma-separated gates that must be open (default: G0)")
    gate_parser.add_argument("--today", help="review as of this date (YYYY-MM-DD)")
    gate_parser.add_argument("--json", dest="json_path", help="write the review data here")
    gate_parser.add_argument("--md", help="write the review here (default: stdout)")

    skills_parser = sub.add_parser("skills", help="the AI skill atlas, and a learning path for a person")
    skills_parser.add_argument("--background", choices=["non-technical", "software", "data", "creative", "business"],
                               help="where you are starting from")
    skills_parser.add_argument("--goal", choices=["job", "freelance", "automate", "build", "govern"],
                               help="what the learning is for")
    skills_parser.add_argument("--hours", type=int, default=6, help="hours a week you can spend (default 6)")
    skills_parser.add_argument("--language", help="prefer repositories in this language")
    skills_parser.add_argument("--known", help="comma-separated skill ids you already have")
    skills_parser.add_argument("--plan", help="show the skills a saved plan needs instead of a path")
    skills_parser.add_argument("--md", help="write Markdown here (default: stdout)")
    skills_parser.add_argument("--json", dest="json_path", help="write the data here")

    compliance_parser = sub.add_parser("compliance", help="starter DPIA, data map, WCAG and ASVS documents")
    compliance_parser.add_argument("plan", help="plan JSON written by `planner plan --json`")
    compliance_parser.add_argument("--composed", help="version JSON with a composed section, for data entities")
    compliance_parser.add_argument("--dir", help="write every document here")
    compliance_parser.add_argument("--today", help="date the pack is generated for (YYYY-MM-DD)")
    compliance_parser.add_argument("--json", dest="json_path", help="write the pack data here")

    digest_parser = sub.add_parser("digest", help="is this plan still true? what needs a person now?")
    digest_parser.add_argument("plan", help="plan JSON written by `planner plan --json`")
    digest_parser.add_argument("--register", help="evidence register JSON")
    digest_parser.add_argument("--previous", help="the previous plan, to say what moved")
    digest_parser.add_argument("--today", help="review as of this date (YYYY-MM-DD)")
    digest_parser.add_argument("--md", help="write the digest here (default: stdout)")
    digest_parser.add_argument("--json", dest="json_path", help="write the digest data here")

    ai_parser = sub.add_parser("ai", help="what model this machine would use, and whether it answers")
    ai_parser.add_argument("--models", action="store_true", help="list the models the endpoint advertises")
    ai_parser.add_argument("--probe", action="store_true",
                           help="send one real request to each model and report which answer")
    ai_parser.add_argument("--probe-limit", type=int, default=3, help="how many models to probe (default 3)")
    ai_parser.add_argument("--json", dest="json_path", help="write the report here")

    serve_parser = sub.add_parser("serve", help="serve the planner app (accounts, AI plans, web payments)")
    serve_parser.add_argument("--port", type=int, default=int(__import__("os").environ.get("PORT", 8090)))
    serve_parser.add_argument("--host", default="0.0.0.0")
    serve_parser.add_argument("--db", default=None, help="SQLite path (default: planner-data/planner.db)")
    serve_parser.add_argument("--playground", action="store_true",
                              help="serve only the open playground (no accounts, no AI)")

    args = parser.parse_args(argv)
    planner = Planner()
    answers = _load_answers(planner, getattr(args, "answers", None), getattr(args, "set", None) or [])

    if args.command == "questions":
        return _command_questions(planner, args.idea)
    if args.command == "classify":
        return _command_classify(planner, args.idea)
    if args.command == "explain":
        return _command_explain(planner, args.idea, answers, args.area)
    if args.command == "review":
        plan_data = _read_json(args.plan)
        if args.template:
            sys.stdout.write(json.dumps(register_template(plan_data), indent=2) + "\n")
            return 0
        register = _read_json(args.register) if args.register else {}
        result = review(plan_data, register, today=args.today)
        document = render_review(result)
        if args.md:
            _write(args.md, document + "\n")
        else:
            sys.stdout.write(document + "\n")
        if args.json_path:
            _write(args.json_path, json.dumps(result, indent=2) + "\n")
        if args.md:
            s = result["summary"]
            print(f"{s['pass']} open · {s['conditions']} with conditions · {s['blocked']} blocked · "
                  f"{s['failed']} failed — first gate not open: {s['first_gate_not_open'] or 'none'}")
            print(f"review written to {args.md}")
        return 0

    if args.command == "diff":
        old, new = _read_json(args.old), _read_json(args.new)
        result = diff(old, new, old_label=args.old, new_label=args.new)
        document = render_diff(result, planner.areas)
        if args.md:
            _write(args.md, document + "\n")
        else:
            sys.stdout.write(document + "\n")
        if args.json_path:
            _write(args.json_path, json.dumps(result, indent=2) + "\n")
        if args.md:
            moved = len(result["scope"]["all_moves"])
            print(("no change" if result["identical"] else f"{moved} area state change(s)")
                  + f" — diff written to {args.md}")
        return 0

    if args.command == "export":
        return _command_export(args, planner)
    if args.command == "gate":
        return _command_gate(args)
    if args.command == "skills":
        return _command_skills(args, planner)
    if args.command == "compliance":
        return _command_compliance(args)
    if args.command == "digest":
        return _command_digest(args, planner)
    if args.command == "ai":
        return _command_ai(args)

    if args.command == "serve":
        if getattr(args, "playground", False):
            from planner.web.server import serve as serve_playground
            serve_playground(args.port, args.host)
        else:
            from planner.product.server import serve as serve_product
            serve_product(args.port, args.host, getattr(args, "db", None))
        return 0
    if not args.command:
        parser.print_help()
        return 2
    if not args.idea.strip():
        raise SystemExit("the plan needs an idea: a sentence describing the app")
    if args.idea.strip().lower().startswith(("a ", "an ", "the ")) and len(args.idea.split()) < 3:
        raise SystemExit("that idea is too short to plan; say what it does and who it is for")

    result = planner.plan(args.idea, answers)
    document = render(result, planner.areas)
    if args.md:
        with open(args.md, "w", encoding="utf-8") as handle:
            handle.write(document + "\n")
    elif not args.quiet and not args.json_path:
        sys.stdout.write(document + "\n")
    if args.json_path:
        with open(args.json_path, "w", encoding="utf-8") as handle:
            json.dump(result, handle, indent=2, ensure_ascii=False)
            handle.write("\n")
    if args.quiet or args.json_path or args.md:
        print(summary(result))
        if args.md:
            print(f"plan written to {args.md}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
