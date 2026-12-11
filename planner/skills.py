"""The AI skill atlas: fifty skills, their repositories, and a learning path built for a person.

Two things live here.

**The catalogue** (`planner/data/ai-skills.csv`) is 465 repositories across 50 skills, each verified
against the GitHub API on the date in the file: it exists, it is not archived, and its licence is the
one GitHub reports. A skill with fewer than ten says so; nothing is padded to reach a round number.

**The generator** takes three honest inputs — what you already are, what you want, and how much time a
week — and returns a path: three phases, the skills in each, the repositories for each skill filtered
by your language, what it will take in weeks, what to do as proof, and what to skip. It is
deterministic: the same three inputs give the same path, so a change in the answer is a decision you
made, not a model's mood. There is no model in this file at all.
"""
from __future__ import annotations

import csv
import math
import os
from functools import lru_cache
from typing import Any, Dict, List, Optional

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "ai-skills.csv")

BACKGROUNDS = {
    "non-technical": "Not a developer: you work with words, process, people or operations.",
    "software": "You build software already, in some language.",
    "data": "You work with data, SQL or analysis, and want the AI half.",
    "creative": "You make content: words, images, video, design.",
    "business": "You run, sell or decide: product, operations, money, clients.",
}

GOALS = {
    "job": "Get hired for an AI-adjacent role.",
    "freelance": "Sell AI work to clients.",
    "automate": "Automate parts of a job you already have.",
    "build": "Build and ship an AI product of your own.",
    "govern": "Keep AI work safe, compliant and defensible.",
}

# How much a tier is worth to a background, and how much the goal multiplies it. Explicit numbers, so
# the path can be argued with — a black box that recommends a course is not a tool, it is an advert.
TIER_WEIGHT = {
    "non-technical": {"F": 2.4, "E": 0.8, "A": 2.8, "S": 1.8},
    "software": {"F": 1.0, "E": 3.0, "A": 2.0, "S": 1.0},
    "data": {"F": 1.0, "E": 3.0, "A": 1.2, "S": 1.0},
    "creative": {"F": 3.0, "E": 0.5, "A": 2.0, "S": 1.0},
    "business": {"F": 2.0, "E": 1.0, "A": 3.0, "S": 2.2},
}
GOAL_MULTIPLIER = {
    "job": {"F": 1.0, "E": 1.5, "A": 0.9, "S": 0.9},
    "freelance": {"F": 1.2, "E": 0.9, "A": 1.5, "S": 0.6},
    "automate": {"F": 1.2, "E": 0.8, "A": 1.5, "S": 0.5},
    "build": {"F": 1.0, "E": 1.3, "A": 1.3, "S": 0.7},
    "govern": {"F": 0.8, "E": 0.7, "A": 0.9, "S": 2.0},
}
BACKGROUND_BIAS = {
    "non-technical": {"agents": 1.2, "ops": 1.1, "domain": 1.1, "engineering": 0.7},
    "software": {"engineering": 1.3, "agents": 1.1, "domain": 1.0},
    "data": {"engineering": 1.3, "safety": 1.1, "domain": 1.0},
    "creative": {"creative": 1.6, "agents": 1.1, "domain": 0.9},
    "business": {"domain": 1.5, "ops": 1.2, "strategy": 1.2},
}
# The goal decides which *kind* of work is worth hours; the background decides what is already easy.
GOAL_CATEGORY = {
    "job": {"engineering": 1.3, "agents": 1.2, "safety": 1.1, "strategy": 1.0, "domain": 0.9,
            "ops": 0.9, "creative": 0.8},
    "freelance": {"creative": 1.3, "agents": 1.2, "domain": 1.2, "ops": 1.1, "engineering": 1.0,
                  "strategy": 0.9, "safety": 0.8},
    "automate": {"agents": 1.5, "ops": 1.4, "domain": 1.3, "engineering": 1.0, "creative": 0.8,
                 "safety": 0.8, "strategy": 0.7},
    "build": {"agents": 1.3, "engineering": 1.2, "domain": 1.0, "creative": 1.0, "strategy": 1.0,
              "ops": 0.9, "safety": 0.8},
    "govern": {"safety": 1.8, "strategy": 1.5, "ops": 1.0, "engineering": 0.9, "domain": 0.9,
               "agents": 0.7, "creative": 0.5},
}

# Which of the planner's 72 areas each skill actually serves, so a plan can say what to learn to build
# *this* thing rather than in general.
SKILL_AREAS = {
    "agents": ["P3", "P4", "T2", "T13", "S7"],
    "workflow-automation": ["D2", "O1", "O2", "P4"],
    "rag": ["T3", "T13", "R2", "P12", "T4"],
    "ai-coding": ["T11", "D5", "T9", "D6"],
    "ai-apps": ["T1", "P6", "P7", "D7"],
    "ml": ["T13", "R8", "P5"],
    "fine-tuning": ["T13", "R8", "T12"],
    "python-sql": ["T2", "T3", "T6", "P12"],
    "data-engineering": ["T3", "R8", "P12", "O4"],
    "mlops": ["O1", "T6", "T7", "T12", "T13"],
    "multimodal": ["T13", "P10", "T7"],
    "prompting": ["T13", "P4", "D5"],
    "ai-video": ["P10", "D9", "P8"],
    "ai-media": ["P8", "P10", "D9"],
    "geo": ["D9", "S3", "P10"],
    "ai-strategy": ["S1", "S3", "S7", "S8", "P3"],
    "ai-governance": ["R4", "R7", "R12", "O8", "R2"],
    "ai-security": ["R1", "R6", "D5", "R9"],
    "judgment": ["S10", "D5", "R6"],
    "communication": ["D12", "D1", "S1", "D8"],
    "vector-search": ["T7", "T3", "T12"],
    "voice": ["P7", "T13", "P9"],
    "recommenders": ["T13", "O4", "D10"],
    "forecasting": ["S6", "O4", "T12", "O5"],
    "causal": ["S8", "O4", "O7", "S10"],
    "reinforcement-learning": ["T13", "O7"],
    "graph-ml": ["T3", "T4", "T13"],
    "data-quality": ["R8", "T3", "D5"],
    "edge-ai": ["T1", "T7", "T12", "P5"],
    "synthetic-data": ["R2", "R8", "D5"],
    "support-automation": ["D11", "O2", "P4"],
    "crm-automation": ["D9", "O5", "D8"],
    "marketing-analytics": ["D9", "P12", "O4", "O5"],
    "finance-ops": ["S6", "O5", "D4"],
    "document-ops": ["T3", "O11", "D12"],
    "identity": ["T5", "R1", "P1"],
    "payments": ["S5", "S6", "R3", "R4"],
    "localization": ["P11", "O9", "S9"],
    "accessibility": ["P9", "R4", "D5"],
    "security-ops": ["R1", "R9", "O3", "T9"],
    "workflow-engines": ["D2", "T8", "O1"],
    "geospatial": ["T3", "T10", "S9"],
    "iot": ["T8", "P5", "O1", "T10"],
    "robotics": ["P5", "R6", "T8"],
    "science": ["R8", "D5", "T10"],
    "climate": ["T3", "S9", "O4"],
    "education": ["P1", "R10", "P9", "D10"],
    "messaging": ["P4", "D11", "R6"],
    "knowledge-mgmt": ["D12", "T3", "P12"],
    "model-governance": ["R4", "R7", "O8", "T13"],
}

# The spine of each goal: the skills that actually get you there, so a high-scoring incidental
# (geospatial for "automate my week") cannot crowd out the thing the goal is about.
SPINE = {
    # How much the goal itself depends on this skill. Explicit, so the path can be argued with.
    "automate": {"workflow-automation": 4.0, "ai-apps": 3.5, "prompting": 3.0, "document-ops": 2.0,
                 "support-automation": 2.0, "crm-automation": 1.5, "messaging": 1.0,
                 "knowledge-mgmt": 0.5, "finance-ops": 1.0, "data-engineering": 0.5},
    "build": {"ai-coding": 3.5, "ai-apps": 3.0, "agents": 3.0, "rag": 2.5, "python-sql": 3.0,
              "prompting": 1.5, "mlops": 2.0, "vector-search": 1.5, "fine-tuning": 1.0, "ml": 2.0,
              "payments": 1.0, "identity": 1.5},
    "job": {"python-sql": 4.0, "ml": 2.5, "data-engineering": 2.5, "mlops": 2.0, "ai-coding": 2.5,
            "agents": 2.5, "rag": 2.0, "fine-tuning": 1.5, "ai-security": 2.0, "vector-search": 1.5,
            "data-quality": 1.5, "ai-governance": 2.0, "prompting": 1.5},
    "freelance": {"ai-apps": 4.0, "prompting": 3.0, "ai-media": 2.5, "ai-video": 2.0,
                  "workflow-automation": 2.5, "geo": 2.5, "communication": 2.0,
                  "support-automation": 1.5, "accessibility": 1.5, "ai-strategy": 2.0},
    "govern": {"ai-governance": 4.0, "ai-security": 3.5, "model-governance": 3.0, "judgment": 2.5,
               "synthetic-data": 2.0, "ai-strategy": 2.0, "security-ops": 2.0, "data-quality": 1.5,
               "communication": 1.5},
}

PROJECTS = {
    "agents": "Build an agent that does one narrow task with three tools, and a test that fails when it invents a tool call.",
    "workflow-automation": "Automate one repetitive step of your own week end to end, with a log you would show a colleague.",
    "rag": "Index 50 of your own documents and answer ten questions with citations, including two the documents do not answer.",
    "ai-coding": "Ship a small tool with an agent in the loop: tests first, and a review note for every diff it wrote.",
    "ai-apps": "Build and deploy a one-screen app that solves your own annoyance, with a real URL you can share.",
    "ml": "Train a model on a dataset you collected or cleaned yourself, and report what it gets wrong.",
    "fine-tuning": "Fine-tune a small open model on 500 examples you wrote, and show the eval that proves it learned something.",
    "python-sql": "Take a messy spreadsheet to a normalised SQLite database, then answer five questions in SQL and five in Python.",
    "data-engineering": "Build a pipeline that ingests a public source daily, validates it, and fails loudly when the shape changes.",
    "mlops": "Serve one model behind an endpoint with logs, a latency budget and a cost number per thousand calls.",
    "multimodal": "Classify or extract from 100 images or pages, and measure accuracy against a hand-labelled sample.",
    "prompting": "Write a prompt spec with examples, a failure catalogue and a test set of 20 inputs, then improve it measurably.",
    "ai-video": "Produce a 60-second explainer end to end: script, voice, captions, edit — and note what a human still had to do.",
    "ai-media": "Produce a small brand pack (images, voice, music) and document the licence of every tool and output.",
    "geo": "Make one page of your own site legible to answer engines: structure, entities, llms.txt, and a before/after check.",
    "ai-strategy": "Write the one-page case for an AI project: bottleneck, users, cost, the thing that would make you stop.",
    "ai-governance": "Classify an AI feature against the risk tiers, fill a DPIA and a model card for it, and get one person to sign.",
    "ai-security": "Red-team an AI feature you built: 20 attacks, what landed, what you fixed, what you accepted.",
    "judgment": "Take ten confident model answers in your domain and mark each true, false or unverifiable, with the source you checked.",
    "communication": "Explain one system to two audiences in writing: the person funding it and the person operating it.",
    "vector-search": "Compare two indexes on your own data: recall at 10, latency and cost, with a harness you can re-run.",
    "voice": "Build a voice loop that answers a question and interrupts cleanly, and measure round-trip latency.",
    "recommenders": "Build a baseline popularity ranker and beat it on held-out data with a reason for the lift.",
    "forecasting": "Forecast one series you care about, with intervals, and check the intervals against what happened.",
    "causal": "Design and analyse one experiment, including a power calculation and what you would have concluded wrongly.",
    "reinforcement-learning": "Train an agent in a small environment and write the reward-hacking story you had to fix.",
    "graph-ml": "Model one domain as a graph, run a query that would be painful in SQL, and explain the schema.",
    "data-quality": "Add expectations to a dataset that currently has none, and make the pipeline fail on a real drift.",
    "edge-ai": "Take a small model to an edge target: quantise it, measure the accuracy lost and the latency gained.",
    "synthetic-data": "Generate a synthetic version of a dataset and show what it preserves and what it leaks.",
    "support-automation": "Automate the top ten support questions with a human hand-off, and measure deflection honestly.",
    "crm-automation": "Clean a pipeline, automate the follow-up, and prove the data got better rather than bigger.",
    "marketing-analytics": "Instrument one funnel with consent-respecting analytics and answer what actually converted.",
    "finance-ops": "Automate reconciliation for one account and prove the books still balance to the penny.",
    "document-ops": "Turn 200 pages into searchable structured text with the originals traceable, and measure extraction error.",
    "identity": "Put sign-in and per-object permissions in front of an AI endpoint, with a test that proves a stranger is refused.",
    "payments": "Take one payment end to end in test mode, including failure, refund and a webhook that is not trusted blindly.",
    "localization": "Ship one screen in a second language with pseudo-localisation, and fix what breaks.",
    "accessibility": "Audit one real flow with a keyboard and a screen reader, and fix the three worst failures.",
    "security-ops": "Write five detections for your own stack, with a test event for each and a runbook when one fires.",
    "workflow-engines": "Model a multi-step business process with retries and compensation, and kill it halfway to see it recover.",
    "geospatial": "Map one dataset with correct projections, and show the bug a wrong projection would have caused.",
    "iot": "Take telemetry from a device or a simulator to a dashboard and an alert that does not cry wolf.",
    "robotics": "Simulate one motion task, then state the safety limit you would not cross on real hardware.",
    "science": "Reproduce one published analysis, and write down every place your numbers differ.",
    "climate": "Build one emissions or grid calculation with units checked, and compare against a published figure.",
    "education": "Build a short learning path with assessment, and test it on three real people.",
    "messaging": "Ship a bot into a real chat room with rate limits, privacy and a kill switch.",
    "knowledge-mgmt": "Make one team's documents findable with permissions intact, and measure time-to-answer before and after.",
    "model-governance": "Write the model card and register entry for a system you built, and make someone else audit it.",
}


@lru_cache(maxsize=1)
def catalogue() -> List[Dict[str, Any]]:
    """Fifty skills with their verified repositories. Cached: the CSV does not change while running."""
    if not os.path.isfile(DATA):
        return []
    skills: Dict[str, Dict[str, Any]] = {}
    with open(DATA, newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            skill = skills.setdefault(row["skill_id"], {
                "id": row["skill_id"], "name": row["skill_name"], "category": row["category"],
                "tier": row["tier"], "hours": int(row["hours"] or 0), "repositories": [],
                "verified_on": row["verified_on"],
            })
            skill["repositories"].append({
                "repo": row["repo"], "url": row["url"], "licence": row["licence"],
                "language": row["language"], "stars": int(row["stars"] or 0),
                "pushed": row["pushed"],
            })
    for skill in skills.values():
        skill["repositories"].sort(key=lambda item: -item["stars"])
        skill["short"] = max(0, 10 - len(skill["repositories"]))
    return list(skills.values())


def verified_on() -> str:
    rows = catalogue()
    return rows[0]["verified_on"] if rows else ""


def by_id(skill_id: str) -> Optional[Dict[str, Any]]:
    return next((skill for skill in catalogue() if skill["id"] == skill_id), None)


def _score(skill: dict, background: str, goal: str) -> float:
    weight = TIER_WEIGHT[background][skill["tier"]]
    weight *= GOAL_MULTIPLIER[goal][skill["tier"]]
    weight *= BACKGROUND_BIAS[background].get(skill["category"], 1.0)
    weight *= GOAL_CATEGORY[goal].get(skill["category"], 1.0)
    # A skill nobody can use without a prerequisite is delayed by the closure, not promoted by it.
    weight -= 0.05 * skill.get("short", 0)
    weight += SPINE[goal].get(skill["id"], 0.0)
    return weight


def _repos(skill: dict, language: Optional[str], limit: int = 3) -> List[dict]:
    repositories = skill["repositories"]
    if language:
        preferred = [item for item in repositories if (item["language"] or "").lower() == language.lower()]
        rest = [item for item in repositories if item not in preferred]
        repositories = preferred + rest
    return repositories[:limit]


def _closure(ids: List[str]) -> List[str]:
    """Prerequisites come before the thing that needs them, or the path lies about the order."""
    from tools.ai_skills_source import SKILLS

    prerequisites = {skill_id: prereqs for skill_id, _, _, _, _, _, prereqs in SKILLS}
    ordered: List[str] = []

    def add(skill_id: str) -> None:
        for prerequisite in prerequisites.get(skill_id, []):
            if prerequisite not in ordered:
                add(prerequisite)
        if skill_id not in ordered:
            ordered.append(skill_id)

    for skill_id in ids:
        add(skill_id)
    return ordered


def _project(skill_id: str) -> str:
    return PROJECTS.get(skill_id, "Build something small with this and show it to one person who would use it.")


def _require(skill_id: str) -> Dict[str, Any]:
    """The atlas row, or an error naming the id — never a silent None in a path."""
    skill = by_id(skill_id)
    if skill is None:
        raise KeyError(f"{skill_id!r} is not in the atlas")
    return skill


def plan_for(background: str, goal: str, hours_per_week: int = 6, *, language: Optional[str] = None,
             known: Optional[List[str]] = None, permissive_only: bool = False) -> Dict[str, Any]:
    """A three-phase path from where you are to something you can show, in your own hours."""
    if background not in BACKGROUNDS:
        raise ValueError(f"background must be one of {', '.join(BACKGROUNDS)}")
    if goal not in GOALS:
        raise ValueError(f"goal must be one of {', '.join(GOALS)}")
    try:
        hours_per_week = int(hours_per_week)
    except (TypeError, ValueError):
        raise ValueError("hours a week must be a whole number") from None
    if hours_per_week < 1:
        raise ValueError("hours a week must be at least 1")
    hours_per_week = min(60, hours_per_week)
    known = [item.strip().lower() for item in (known or []) if str(item).strip()]
    skills = [skill for skill in catalogue() if skill["id"] not in known]
    if not skills:
        raise ValueError("no skills to choose from — the atlas file is missing")

    ranked = sorted(skills, key=lambda skill: (-_score(skill, background, goal), skill["hours"], skill["id"]))
    # A path is a budget, not a wish list: pick the best-scoring skills until the hours are spent.
    budget = {"automate": 100, "govern": 120, "freelance": 150, "build": 180, "job": 200}[goal]
    selected: List[dict] = []
    spent = 0
    for skill in ranked:
        if len(selected) >= 6 or spent >= budget:
            break
        if skill["hours"] > 60 and len(selected) >= 2:
            continue  # one big skill is enough to learn at a time
        selected.append(skill)
        spent += skill["hours"]
    if len(selected) < 3:
        selected = ranked[:3]

    chosen = _closure([skill["id"] for skill in selected])
    picked = [_require(skill_id) for skill_id in chosen]
    # Closure must never re-teach something the person already has.
    picked = [skill for skill in picked if skill["id"] not in known]
    # Prerequisites count against the budget too; if closure pushed it over, drop the weakest addition.
    while len(picked) > 4 and sum(skill["hours"] for skill in picked) > budget + 60:
        scores = {skill["id"]: _score(skill, background, goal) for skill in picked}
        weakest = min(picked, key=lambda skill: (scores[skill["id"]], skill["hours"]))
        picked = [skill for skill in picked if skill["id"] != weakest["id"]]
        if weakest["id"] not in [skill["id"] for skill in selected]:
            continue
        selected = [skill for skill in selected if skill["id"] != weakest["id"]]

    # Three phases: what has to work first, what you apply it to, and the thing you show.
    if len(picked) >= 5:
        phases = [picked[:2], picked[2:-1], picked[-1:]]
    elif len(picked) == 4:
        phases = [picked[:1], picked[1:3], picked[3:]]
    elif len(picked) == 3:
        phases = [picked[:1], picked[1:2], picked[2:]]
    else:
        phases = [picked[:1], [], picked[1:]]

    names = ["Foundations", "Applied", "Proof"]
    total_hours = sum(skill["hours"] for skill in picked)
    build_share = 0.35
    weeks_total = max(2, math.ceil((total_hours * (1 + build_share)) / hours_per_week))

    output_phases = []
    for index, (name, group) in enumerate(zip(names, phases)):
        if not group:
            continue
        phase_hours = sum(skill["hours"] for skill in group)
        output_phases.append({
            "name": name,
            "hours": phase_hours,
            "weeks": max(1, math.ceil(phase_hours / hours_per_week)),
            "skills": [{
                "id": skill["id"], "name": skill["name"], "tier": skill["tier"],
                "hours": skill["hours"],
                "why": _why(skill, background, goal),
                "repositories": _repos(skill, language),
                "short": skill["short"],
            } for skill in group],
            "project": _project(group[0]["id"] if index == 2 else group[-1]["id"]),
        })

    skip = [{"id": skill["id"], "name": skill["name"], "hours": skill["hours"],
             "why": f"worth {skill['hours']} hours, but it does not move a {goal} goal from a {background} start"}
            for skill in sorted(skills, key=lambda skill: (_score(skill, background, goal), skill["hours"]))[:3]]

    best_language = _best_language(output_phases)
    return {
        "background": background, "goal": goal, "hours_per_week": hours_per_week,
        "weeks": weeks_total, "hours": round(total_hours * (1 + build_share)),
        "phases": output_phases, "skip": skip,
        "language": language or best_language,
        "verified_on": verified_on(),
        "notes": [
            "Hours are estimates from the atlas, not promises: they assume focused work and include "
            f"{int(build_share * 100)}% for building the proof.",
            "A repository in a path is a listing, not an endorsement: nothing here was run, and the "
            "licence is the one GitHub reports.",
            "Deterministic: the same background, goal and hours give this same path.",
        ],
    }


def _why(skill: dict, background: str, goal: str) -> str:
    tier = {"F": "foundation", "E": "engineering", "A": "application", "S": "assurance"}[skill["tier"]]
    article = "an" if tier[0] in "aeiou" else "a"
    return (f"{skill['name']} is {article} {tier} skill worth about {skill['hours']} hours, and it is the "
            f"shortest route from a {background} background to {goal} work.")


def _best_language(phases: List[dict]) -> str:
    counts: Dict[str, int] = {}
    for phase in phases:
        for skill in phase["skills"]:
            for repo in skill["repositories"]:
                if repo["language"]:
                    counts[repo["language"]] = counts.get(repo["language"], 0) + 1
    return max(counts, key=lambda key: (counts[key], key)) if counts else "Python"


def for_plan(plan: dict, areas: Optional[Dict[str, dict]] = None, limit: int = 5) -> Dict[str, Any]:
    """Which skills this particular plan needs, ranked by how many of its required areas they serve."""
    required = set(plan.get("required") or [])
    scores: List[tuple] = []
    for skill in catalogue():
        served = [area for area in SKILL_AREAS.get(skill["id"], []) if area in required]
        if served:
            scores.append((len(served), skill["hours"], skill))
    scores.sort(key=lambda item: (-item[0], item[1], item[2]["id"]))
    if not scores:
        # A plan that names no areas still gets the core every build needs.
        core = ["prompting", "python-sql", "ai-apps", "data-engineering", "ai-security"]
        core_skills = [_require(skill_id) for skill_id in core if by_id(skill_id)]
        scores = [(0, skill["hours"], skill) for skill in core_skills][:limit]
    chosen = [{"id": skill["id"], "name": skill["name"], "hours": skill["hours"],
               "areas": [area for area in SKILL_AREAS.get(skill["id"], []) if area in required],
               "area_titles": ([((areas or {}).get(area) or {}).get("title", area)
                                for area in SKILL_AREAS.get(skill["id"], []) if area in required]
                               or ["the core every plan needs"]),
               "repositories": skill["repositories"][:2], "verified_on": skill["verified_on"]}
              for _, _, skill in scores[:limit]]
    return {"skills": chosen, "verified_on": verified_on(),
            "note": "Ranked by how many of this plan's required areas each skill serves. "
                    "A listing is not an endorsement."}


def render_markdown(data: dict) -> str:
    if "phases" not in data:
        lines = ["# Skills for this plan", "",
                 f"Ranked by how many required areas each serves. Verified {data.get('verified_on')}.", ""]
        for skill in data["skills"]:
            lines.append(f"## {skill['name']} · {skill['hours']}h")
            lines.append(f"Serves: {', '.join(skill['area_titles'])}")
            for repo in skill["repositories"]:
                lines.append(f"- {repo['repo']} — {repo['licence']} · {repo['stars']} stars")
            lines.append("")
        lines.append(data.get("note", ""))
        return "\n".join(lines) + "\n"

    lines = [f"# A path to {data['goal']} work, from a {data['background']} start", "",
             f"{data['weeks']} weeks at {data['hours_per_week']} hours a week · about {data['hours']} hours total · "
             f"mostly {data['language']} · atlas verified {data['verified_on']}", ""]
    for phase in data["phases"]:
        lines += [f"## {phase['name']} — {phase['weeks']} week(s), {phase['hours']} hours", ""]
        for skill in phase["skills"]:
            lines.append(f"### {skill['name']} ({skill['hours']}h)")
            lines.append(skill["why"])
            for repo in skill["repositories"]:
                lines.append(f"- [{repo['repo']}]({repo['url']}) — {repo['licence']}, {repo['language'] or '—'}, "
                             f"{repo['stars']} stars")
            lines.append("")
        lines += [f"**Do this:** {phase['project']}", ""]
    if data.get("skip"):
        lines += ["## What to skip for now", ""]
        for skill in data["skip"]:
            lines.append(f"- {skill['name']} ({skill['hours']}h) — {skill['why']}")
        lines.append("")
    lines += ["## Notes", ""] + [f"- {note}" for note in data["notes"]]
    return "\n".join(lines) + "\n"
