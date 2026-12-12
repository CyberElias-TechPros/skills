#!/usr/bin/env python3
"""Repository hygiene check for every slot in the directory (GitHub API only).

For each repository: does it have a SECURITY.md, a dependabot config, CI workflows,
a lockfile, and is it archived? Four cheap questions that separate a maintained
project from a code dump. No code is cloned and nothing is executed.

Usage:  python3 hygiene.py            (writes hygiene.csv + hygiene-summary.json)
"""
import csv
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import catalogue

LOCKFILES = ["package-lock.json","pnpm-lock.yaml","yarn.lock","bun.lockb","poetry.lock",
             "Pipfile.lock","requirements.txt","go.sum","Cargo.lock","composer.lock","Gemfile.lock"]

def gh(path):
    out = subprocess.run(["gh","api",path], capture_output=True, text=True, timeout=45)
    return out.stdout if out.returncode == 0 else ""

def check(repo):
    names = set()
    for p in (f"repos/{repo}/contents",
              f"repos/{repo}/contents/.github",
              f"repos/{repo}/contents/.github/workflows"):
        raw = gh(p)
        if not raw: continue
        try:
            for item in json.loads(raw):
                names.add(item["name"])
        except Exception:
            pass
    return repo, {
        "security_md": any(n.upper().startswith("SECURITY") for n in names),
        "dependabot": "dependabot.yml" in names or "dependabot.yaml" in names,
        "workflows":  sum(1 for n in names if n.endswith((".yml",".yaml"))) if ".github" else 0,
        "lockfile":   next((l for l in LOCKFILES if l in names), ""),
    }

def main():
    repos = sorted({s for _, l in catalogue.DOMAINS.values() for s in l})
    with ThreadPoolExecutor(max_workers=8) as ex:
        res = dict(ex.map(check, repos))
    ver = {r["repo"]: r for r in csv.DictReader(
        open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "verification.csv")))}
    rows = []
    for repo in repos:
        h, v = res[repo], ver[repo]
        rows.append({"repo": repo, "url": f"https://github.com/{repo}",
                     "archived": v["archived"], "last_push": v["last_push"],
                     "licence_class": v["licence_class"],
                     "security_md": "yes" if h["security_md"] else "no",
                     "dependabot": "yes" if h["dependabot"] else "no",
                     "workflows": h["workflows"], "lockfile": h["lockfile"] or "none"})
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hygiene.csv")
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    c = Counter
    print(json.dumps({
        "repos": len(rows),
        "security_md": c(r["security_md"] for r in rows)["yes"],
        "dependabot": c(r["dependabot"] for r in rows)["yes"],
        "has_workflows": sum(1 for r in rows if r["workflows"] > 0),
        "has_lockfile": sum(1 for r in rows if r["lockfile"] != "none"),
        "archived": sum(1 for r in rows if r["archived"].lower() == "true"),
    }, indent=2))

if __name__ == "__main__":
    main()
