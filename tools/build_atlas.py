"""Generate the app's own AI skill atlas from `tools/atlas_source.py` and the live catalogue.

Each skill becomes `skills/atlas/<slug>/SKILL.md`: a trigger, this repository's invariants, a
procedure, the gates that prove it, the anti-patterns that waste a review, and at least ten verified
source repositories drawn from the catalogue (licence, state and verification date included).

Nothing is fetched at build time and nothing is invented: the sources are rows that already passed
`directory/verify.py`, and the commands are the ones this repository actually runs.

    python3 tools/build_atlas.py            # write skills/atlas/**
    python3 tools/build_atlas.py --check    # fail if the committed atlas is stale

Generated, never edited. The content lives in `tools/atlas_source.py`.
"""
from __future__ import annotations

import argparse
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CATALOGUE = os.path.join(ROOT, "app", "data", "catalogue.json")
ATLAS = os.path.join(ROOT, "skills", "atlas")
MIN_SOURCES = 10
MAX_SOURCES = 12


def load_catalogue() -> dict:
    with open(CATALOGUE, encoding="utf-8") as handle:
        return json.load(handle)


def _score(row: dict, keywords: list[str]) -> tuple[int, int, int]:
    text = " ".join(str(row.get(key) or "") for key in ("n", "s", "desc", "t", "d")).lower()
    hits = sum(1 for word in keywords if word.lower() in text)
    active = 1 if row["m"] == "active" else 0
    return (hits, row["q"], active)


def pick_sources(catalogue: dict, skill: dict, limit: int = MAX_SOURCES) -> list[dict]:
    """At least ten verified rows, ranked by keyword fit, then quality, then maintenance state."""
    pack = skill["pack"]
    rows = [row for row in catalogue["rows"] if row["p"] == pack]
    seen, unique = set(), []
    for row in rows:
        if row["s"] in seen:
            continue
        seen.add(row["s"])
        unique.append(row)
    ranked = sorted(unique, key=lambda row: (-_score(row, skill["keywords"])[0],
                                             -_score(row, skill["keywords"])[1],
                                             -_score(row, skill["keywords"])[2],
                                             row["n"].lower()))
    return ranked[:limit]


def _tidy(text: str) -> str:
    return " ".join(str(text).split())


def _description(skill: dict, count: int) -> str:
    first = _tidy(skill["purpose"])
    if len(first) > 160:
        cut = first[:157].rsplit(" ", 1)[0]
        first = cut + "…"
    return (f"{first} Use when working on {skill['pack']}-20 concerns in the Skills Directory "
            f"repository; {count} verified sources, this app's gates and its anti-patterns.")


def front_matter(skill: dict, description: str) -> str:
    return ("---\n"
            f"name: {skill['slug']}\n"
            f"description: {description}\n"
            "license: CC-BY-4.0\n"
            "version: \"1.0.0\"\n"
            "metadata:\n"
            f"  pack: {skill['pack']}-20\n"
            f"  areas: {', '.join(skill['areas'])}\n"
            f"  domain-master: skills/{skill['master']}/SKILL.md\n"
            "---\n")


def render_skill(skill: dict, sources: list[dict], generated: str) -> str:
    table = ["| Repository | Licence | State | Verified | What it is |", "|---|---|---|---|---|"]
    for row in sources:
        desc = _tidy(row.get("desc") or "")[:110]
        if len(_tidy(row.get("desc") or "")) > 110:
            desc = desc.rsplit(" ", 1)[0] + "…"
        table.append(
            f"| [`{row['s']}`]({row['u']}) | {row['l']} ({row['lc']}) | {row['m']} | {row['v']} | {desc} |"
        )
    body = [
        f"# {skill['title']}",
        "",
        _tidy(skill["purpose"]),
        "",
        "## When to use this",
        "",
        *[f"- {_tidy(item)}" for item in skill["when"]],
        "",
        "## What this app already does",
        "",
        *[f"- {_tidy(item)}" for item in skill["context"]],
        "",
        "## Procedure",
        "",
        *[f"{index}. {_tidy(step)}" for index, step in enumerate(skill["procedure"], start=1)],
        "",
        "## Gates — none of these may fail",
        "",
        "```console",
        *[_tidy(command) for command in skill["gates"]],
        "```",
        "",
        "## Anti-patterns in this app",
        "",
        *[f"- {_tidy(item)}" for item in skill["anti"]],
        "",
        f"## Sources — {len(sources)} verified repositories",
        "",
        *table,
        "",
        (f"These are catalogue rows verified on {generated}; the licence shown is what GitHub reports. "
        "Read a licence before copying code, and prefer the repository's own documentation over any "
        "summary. The generic method for this discipline is "
        f"[`skills/{skill['master']}/SKILL.md`](../../{skill['master']}/SKILL.md); this file is the "
        "app-specific procedure derived from it and from these sources."),
        "",
        "---",
        "",
        "Generated by `tools/build_atlas.py` from `tools/atlas_source.py` and "
        "`app/data/catalogue.json`. Do not edit by hand.",
        "",
    ]
    return front_matter(skill, _description(skill, len(sources))) + "\n" + "\n".join(body)


def render_readme(skills: list[dict], sources_by_slug: dict[str, list[dict]], generated: str) -> str:
    lines = [
        "# The app's AI skill atlas",
        "",
        "One skill per discipline this application needs to be built, shipped and operated — written "
        "for **this repository**: its files, its commands, its failure modes, its gates.",
        "",
        "The 13 domain masters in `skills/` explain how each discipline works in general. These files "
        "answer the narrower question: what does that discipline mean *here*, and what must an agent do "
        "before it touches this code?",
        "",
        f"{len(skills)} skills, each with at least {MIN_SOURCES} verified source repositories from the "
        f"catalogue (verified {generated}). Everything is generated; edit `tools/atlas_source.py` and run "
        "`python3 tools/build_atlas.py`.",
        "",
        "| Skill | Pack | Sources | What it protects |",
        "|---|---|---|---|",
    ]
    for skill in skills:
        lines.append(
            f"| [`{skill['slug']}`]({skill['slug']}/SKILL.md) | {skill['pack']}-20 "
            f"| {len(sources_by_slug[skill['slug']])} | {_tidy(skill['purpose'])[:120]} |"
        )
    lines += [
        "",
        "## How to use one",
        "",
        "Load the skill when its trigger fires, follow the procedure, run every gate before opening a "
        "pull request, and read the anti-patterns before arguing with a reviewer. The source table is "
        "there for depth: each repository is a place to see the practice in a real codebase, with the "
        "licence visible so you know what may be copied.",
        "",
        "## Why the sources are repositories, not copied text",
        "",
        "A skill is a procedure, not an anthology. Pasting ten repositories' prose into one file "
        "produces a document nobody can follow and a licence problem nobody can audit. So the atlas "
        "cites each source, states its licence and says what it is, and keeps the distillation in the "
        "procedure above. The vendored, MIT-only originals behind the domain masters remain in "
        "`skills/*/sources/`.",
        "",
        "## Read the sources locally",
        "",
        "The atlas cites 248 distinct repositories. To read their READMEs offline, with the licence "
        "and commit recorded in each file:",
        "",
        "```console",
        "python3 tools/vendor_atlas_sources.py --all",
        "```",
        "",
        "This writes `.atlas-sources/<skill>/<owner>--<repo>.md` (git-ignored, about 4 MB). Rows whose "
        "licence is `unclear` or `absent` are skipped: they are cited, never copied.",
        "",
        "## Check it",
        "",
        "```console",
        "python3 tools/build_atlas.py --check",
        "python3 -m unittest app.tests.test_skill_atlas",
        "```",
        "",
    ]
    return "\n".join(lines)


def build() -> dict[str, bytes]:
    sys.path.insert(0, ROOT)
    from tools.atlas_source import MASTERS, SKILLS

    catalogue = load_catalogue()
    generated = catalogue["generated"]
    packs = {pack["code"] for pack in catalogue["packs"]}
    areas = {area["id"] for area in catalogue["areas"]}
    seen: set[str] = set()
    files: dict[str, bytes] = {}
    sources_by_slug: dict[str, list[dict]] = {}

    for skill in SKILLS:
        slug = skill["slug"]
        if slug in seen:
            raise SystemExit(f"duplicate atlas skill: {slug}")
        seen.add(slug)
        if skill["pack"] not in packs:
            raise SystemExit(f"{slug}: unknown pack {skill['pack']}")
        missing = [area for area in skill["areas"] if area not in areas]
        if missing:
            raise SystemExit(f"{slug}: unknown planning areas {missing}")
        if skill["master"] not in MASTERS:
            raise SystemExit(f"{slug}: unknown domain master {skill['master']}")
        sources = pick_sources(catalogue, skill)
        if len(sources) < MIN_SOURCES:
            raise SystemExit(f"{slug}: only {len(sources)} sources in {skill['pack']}-20")
        sources_by_slug[slug] = sources
        files[os.path.join(ATLAS, slug, "SKILL.md")] = render_skill(skill, sources, generated).encode("utf-8")

    manifest = {
        "generated": generated,
        "count": len(SKILLS),
        "min_sources": MIN_SOURCES,
        "skills": [{
            "slug": skill["slug"], "title": skill["title"], "pack": f"{skill['pack']}-20",
            "areas": skill["areas"], "master": f"skills/{skill['master']}/SKILL.md",
            "sources": [row["s"] for row in sources_by_slug[skill["slug"]]],
            "file": f"skills/atlas/{skill['slug']}/SKILL.md",
        } for skill in SKILLS],
    }
    files[os.path.join(ATLAS, "manifest.json")] = (
        json.dumps(manifest, ensure_ascii=False, indent=1) + "\n").encode("utf-8")
    files[os.path.join(ATLAS, "README.md")] = render_readme(SKILLS, sources_by_slug, generated).encode("utf-8")
    return files


def main(check: bool = False) -> int:
    files = build()
    changed: list[str] = []
    for path, content in files.items():
        current = None
        if os.path.isfile(path):
            with open(path, "rb") as handle:
                current = handle.read()
        if current != content:
            changed.append(os.path.relpath(path, ROOT))
            if not check:
                os.makedirs(os.path.dirname(path), exist_ok=True)
                with open(path, "wb") as handle:
                    handle.write(content)
    # A skill that no longer exists must not linger as an installable file.
    if os.path.isdir(ATLAS):
        for name in os.listdir(ATLAS):
            folder = os.path.join(ATLAS, name)
            if not os.path.isdir(folder):
                continue
            skill = os.path.join(folder, "SKILL.md")
            if skill not in files:
                changed.append(os.path.relpath(skill, ROOT))
                if not check:
                    os.remove(skill)
                    if not os.listdir(folder):
                        os.rmdir(folder)
    if check:
        if changed:
            print("skill atlas is out of date: " + ", ".join(sorted(changed)), file=sys.stderr)
            return 1
        print(f"skill atlas is current ({len(files)} files, {len(files) - 2} skills)")
        return 0
    print(f"wrote {len(changed)} changed of {len(files)} atlas file(s)")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    raise SystemExit(main(check=parser.parse_args().check))
