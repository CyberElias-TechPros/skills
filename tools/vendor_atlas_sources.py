"""Copy the atlas's source reading material onto disk, so an agent can read the originals.

The committed atlas cites twelve repositories per skill. This script fetches each one's README (and
`SKILL.md` when the repository publishes one) into `.atlas-sources/`, with a provenance header: source,
URL, licence, verification date, and the commit the file was read from.

Why it is not committed:

- Licences. Some rows are `unclear` or `absent`; those are skipped here and only cited in the atlas.
  Even permissive text bloats the repository and drifts from upstream within days.
- The atlas is a procedure, not an anthology. This directory is reading material for a session, like
  checking out a dependency's source while debugging.

    python3 tools/vendor_atlas_sources.py --all
    python3 tools/vendor_atlas_sources.py --skill offline-first-pwa --limit 3
    python3 tools/vendor_atlas_sources.py --all --dry-run

Requires an authenticated `gh` (the token is read once and used for the GitHub API).
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ATLAS = os.path.join(ROOT, "skills", "atlas")
OUT = os.path.join(ROOT, ".atlas-sources")
COPYABLE = {"permissive", "weak", "strong", "docs"}
MAX_BYTES = 200_000


def token() -> str:
    try:
        return subprocess.run(["gh", "auth", "token"], capture_output=True, text=True, check=True).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return os.environ.get("GITHUB_TOKEN", "")


def api(path: str, auth: str) -> tuple[dict, str]:
    request = urllib.request.Request(f"https://api.github.com{path}", headers={
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {auth}" if auth else "",
        "User-Agent": "skills-directory-atlas",
    })
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read()), response.headers.get("X-GitHub-Api-Version", "")


def readme(owner_repo: str, auth: str) -> tuple[str, str]:
    """The README as markdown, plus the commit it came from. Raises on 404."""
    payload = f"/repos/{owner_repo}/readme"
    request = urllib.request.Request(f"https://api.github.com{payload}", headers={
        "Accept": "application/vnd.github.raw",
        "Authorization": f"Bearer {auth}" if auth else "",
        "User-Agent": "skills-directory-atlas",
    })
    with urllib.request.urlopen(request, timeout=30) as response:
        body = response.read(MAX_BYTES).decode("utf-8", "replace")
    meta, _ = api(f"/repos/{owner_repo}/commits?per_page=1", auth)
    sha = meta[0]["sha"][:12] if isinstance(meta, list) and meta else ""
    return body, sha


def vendor(skill: dict, row: dict, auth: str) -> str:
    owner_repo = row["s"]
    folder = os.path.join(OUT, skill["slug"])
    os.makedirs(folder, exist_ok=True)
    target = os.path.join(folder, owner_repo.replace("/", "--") + ".md")
    if os.path.isfile(target) and os.path.getsize(target) > 0:
        return "already present"
    try:
        body, sha = readme(owner_repo, auth)
    except urllib.error.HTTPError as error:
        return f"no README ({error.code})"
    except (urllib.error.URLError, TimeoutError) as error:
        return f"network: {error}"
    header = (
        f"<!-- source: https://github.com/{owner_repo}\n"
        f"     licence: {row['l']} ({row['lc']}) · state: {row['m']} · verified: {row['v']}\n"
        f"     commit: {sha or 'unknown'} · fetched by tools/vendor_atlas_sources.py\n"
        "     Reading material only; the atlas cites this repository and does not redistribute its text. -->\n\n"
    )
    with open(target, "w", encoding="utf-8") as handle:
        handle.write(header + body)
    return f"wrote {os.path.relpath(target, ROOT)}"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--skill", action="append", default=[], help="slug; repeatable")
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--limit", type=int, default=12)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)

    with open(os.path.join(ATLAS, "manifest.json"), encoding="utf-8") as handle:
        manifest = json.load(handle)
    with open(os.path.join(ROOT, "app", "data", "catalogue.json"), encoding="utf-8") as handle:
        rows = {(row["p"], row["s"]): row for row in json.load(handle)["rows"]}

    chosen = [skill for skill in manifest["skills"]
              if args.all or not args.skill or skill["slug"] in args.skill]
    if not chosen:
        print("no skill matched; pass --all or a slug from skills/atlas/manifest.json", file=sys.stderr)
        return 2

    auth = token()
    plans: list[tuple[dict, dict]] = []
    skipped: list[str] = []
    for skill in chosen:
        pack = skill["pack"].replace("-20", "")
        for slug in skill["sources"][:args.limit]:
            row = rows[(pack, slug)]
            if row["lc"] not in COPYABLE:
                skipped.append(f"{skill['slug']}: {slug} ({row['lc']})")
                continue
            plans.append((skill, row))

    print(f"{len(chosen)} skill(s), {len(plans)} repositories, {len(skipped)} skipped for licence")
    if args.dry_run:
        for skill, row in plans:
            print(f"  {skill['slug']}: {row['s']} ({row['lc']})")
        for line in skipped:
            print(f"  skip {line}")
        return 0

    start = time.time()
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(lambda pair: vendor(pair[0], pair[1], auth), plans))
    written = sum(1 for result in results if result.startswith("wrote"))
    present = sum(1 for result in results if result == "already present")
    failed = [result for result in results if result.startswith(("no README", "network"))]
    print(f"{written} written, {present} already present, {len(failed)} unavailable, "
          f"{len(skipped)} skipped for licence, {time.time() - start:.1f}s")
    for line in failed[:10]:
        print("  " + line)
    print(f"reading material in {os.path.relpath(OUT, ROOT)}/ (git-ignored)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
