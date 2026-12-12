"""Verify the AI skill atlas against the GitHub API and write the CSV the planner reads.

Every repository is checked on the day this runs: it exists, whether it is archived, its licence as
GitHub reports it, its primary language and its last push. Nothing is padded — a skill with fewer than
ten live repositories says so in the CSV, and the loader reports the gap.

    python3 tools/build_ai_skills.py            # verify and write planner/data/ai-skills.csv
    python3 tools/build_ai_skills.py --check    # verify the file matches, without writing

Requires an authenticated `gh` (the repository's own verification pipeline does the same for the
catalogue). Offline, use --check against the committed file.
"""
from __future__ import annotations

import csv
import json
import os
import subprocess
import sys
import time
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tools.ai_skills_source import CANDIDATES, SKILLS  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                   "planner", "data", "ai-skills.csv")
FIELDS = ["skill_id", "skill_name", "category", "tier", "hours", "repo", "url", "licence",
          "language", "stars", "pushed", "archived", "verified_on"]
BATCH = 20

QUERY = """
query($owner0:String!,$name0:String!) {
  r0: repository(owner:$owner0, name:$name0) { nameWithOwner url stargazerCount pushedAt isArchived
                                             licenseInfo { spdxId } primaryLanguage { name } }
}
"""


def _query(slugs: list[str]) -> dict:
    """One GraphQL call for up to twenty repositories, aliased r0..r19."""
    if not slugs:
        return {}
    parts, variables = [], {}
    for index, slug in enumerate(slugs):
        owner, _, name = slug.partition("/")
        variables[f"owner{index}"] = owner
        variables[f"name{index}"] = name
        parts.append(f"r{index}: repository(owner:$owner{index}, name:$name{index}) {{"
                     " nameWithOwner url stargazerCount pushedAt isArchived"
                     " licenseInfo { spdxId } primaryLanguage { name } }")
    query = "query(" + ",".join(f"${key}:String!" for key in variables) + ") {" + " ".join(parts) + "}"
    process = subprocess.run(["gh", "api", "graphql", "-f", "query=" + query]
                             + [f"-f={key}={value}" for key, value in variables.items()],
                             capture_output=True, text=True)
    # A missing repository is a normal answer here (the candidate list is deliberately generous), and
    # gh exits non-zero when the response carries errors. The data is still what we asked for.
    try:
        payload = json.loads(process.stdout)
    except json.JSONDecodeError:
        raise SystemExit(f"gh api graphql failed: {process.stderr.strip()[:300]}") from None
    return payload.get("data") or {}


def verify(slugs: list[str]) -> dict[str, dict]:
    found: dict[str, dict] = {}
    for start in range(0, len(slugs), BATCH):
        batch = slugs[start:start + BATCH]
        data = _query(batch)
        for index, slug in enumerate(batch):
            record = data.get(f"r{index}")
            if record:
                found[slug.lower()] = record
        time.sleep(0.2)
    return found


def _check() -> int:
    """Offline: is the committed CSV internally consistent with the atlas source?

    The dates are not re-verified here — that needs the network. The CSV carries the day it was
    verified, and the loader reports it, so no reader is told today's date by accident.
    """
    problems: list[str] = []
    try:
        with open(OUT, newline="", encoding="utf-8") as handle:
            reader = csv.DictReader(handle)
            rows = list(reader)
            fieldnames = reader.fieldnames or []
    except OSError as error:
        print(f"cannot read {os.path.relpath(OUT)}: {error}")
        return 1
    if fieldnames != FIELDS:
        problems.append(f"header is {fieldnames}, expected {FIELDS}")
    known = {skill_id for skill_id, *_ in SKILLS}
    seen: dict[str, set] = {}
    for line, row in enumerate(rows, start=2):
        skill_id = row.get("skill_id") or ""
        repo = row.get("repo") or ""
        if skill_id not in known:
            problems.append(f"line {line}: skill_id {skill_id!r} is not in the atlas source")
            continue
        if not repo:
            problems.append(f"line {line}: no repository")
            continue
        if row.get("url") != f"https://github.com/{repo}":
            problems.append(f"line {line}: url {row.get('url')!r} does not match repo {repo!r}")
        if not row.get("licence"):
            problems.append(f"line {line}: no licence")
        if row.get("archived") not in ("false", ""):
            problems.append(f"line {line}: {repo} is recorded as archived and should be dropped")
        try:
            date.fromisoformat(row.get("verified_on") or "")
        except ValueError:
            problems.append(f"line {line}: verified_on {row.get('verified_on')!r} is not a date")
        per_skill = seen.setdefault(skill_id, set())
        if repo.lower() in per_skill:
            problems.append(f"line {line}: {repo} is listed twice for {skill_id}")
        per_skill.add(repo.lower())
        if len(per_skill) > 10:
            problems.append(f"line {line}: {skill_id} has more than ten repositories")
    missing = sorted(known - set(seen))
    if missing:
        problems.append(f"no repositories for: {', '.join(missing)}")
    counts = {skill_id: len(repos) for skill_id, repos in seen.items()}
    short = sorted(((count, skill_id) for skill_id, count in counts.items() if count < 10))
    print(f"{len(rows)} rows · {len(counts)} skills · {sum(counts.values())} repositories in "
          f"{os.path.relpath(OUT)}")
    if short:
        print("short of ten live repositories (stated in the CSV, not padded): "
              + ", ".join(f"{skill_id} {count}" for count, skill_id in short))
    if problems:
        for problem in problems:
            print(f"  {problem}")
        print(f"{len(problems)} problem(s) in the atlas CSV")
        return 1
    print("atlas CSV is consistent with tools/ai_skills_source.py")
    return 0


def main(argv: list[str]) -> int:
    check_only = "--check" in argv
    wanted: list[str] = []
    for skill_id, *_ in SKILLS:
        for slug in CANDIDATES[skill_id]:
            if slug.lower() not in wanted:
                wanted.append(slug.lower())

    today = date.today().isoformat()
    rows: list[dict] = []
    if check_only:
        return _check()

    found = verify(wanted)
    missing = [slug for slug in wanted if slug not in found]
    for skill_id, name, category, tier, hours, _, _ in SKILLS:
        seen: set = set()
        for slug in CANDIDATES[skill_id]:
            record = found.get(slug.lower())
            if not record or record.get("isArchived"):
                continue
            if record["nameWithOwner"].lower() in seen:
                continue
            if len(seen) >= 10:
                break  # ten is the brief; the candidate order is the preference order
            seen.add(record["nameWithOwner"].lower())
            licence = (record.get("licenseInfo") or {}).get("spdxId") or "NOASSERTION"
            rows.append({
                "skill_id": skill_id, "skill_name": name, "category": category, "tier": tier,
                "hours": str(hours), "repo": record["nameWithOwner"], "url": record["url"],
                "licence": licence,
                "language": (record.get("primaryLanguage") or {}).get("name") or "",
                "stars": str(record.get("stargazerCount") or 0),
                "pushed": str(record.get("pushedAt") or "")[:10],
                "archived": "false", "verified_on": today,
            })

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)

    counts: dict[str, int] = {}
    for row in rows:
        counts[row["skill_id"]] = counts.get(row["skill_id"], 0) + 1
    short = {skill_id: counts.get(skill_id, 0) for skill_id, *_ in SKILLS if counts.get(skill_id, 0) < 10}
    print(f"wrote {len(rows)} rows for {len(counts)} skills to {os.path.relpath(OUT)}")
    if missing:
        print(f"{len(missing)} candidates do not exist (dropped): {', '.join(missing[:8])}"
              + (" …" if len(missing) > 8 else ""))
    if short:
        print("skills short of ten live repositories (stated, not padded):")
        for skill_id, count in sorted(short.items(), key=lambda pair: pair[1]):
            print(f"  {skill_id}: {count}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
