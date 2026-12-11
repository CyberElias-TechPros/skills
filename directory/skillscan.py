#!/usr/bin/env python3
"""Count SKILL.md files in agent-skill repositories, via the GitHub trees API.

Writes skillscan.json: {repo: {skill_files, truncated, examples[]}}.
A repo that advertises skills but ships none is a red flag; this turns the claim
into a number.
"""
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

def tree(repo):
    try:
        head = subprocess.run(["gh","api",f"repos/{repo}","--jq",".default_branch"],
                              capture_output=True, text=True, timeout=30).stdout.strip()
        out = subprocess.run(["gh","api",f"repos/{repo}/git/trees/{head}?recursive=1","--jq",
                              '{truncated:.truncated, paths:[.tree[] | select(.type=="blob") | .path]}'],
                             capture_output=True, text=True, timeout=120)
        if out.returncode != 0:
            return repo, {"skill_files": None, "error": out.stderr.strip()[:100]}
        d = json.loads(out.stdout)
        hits = [p for p in d["paths"] if p.split("/")[-1].lower() == "skill.md"]
        return repo, {"skill_files": len(hits), "truncated": d["truncated"],
                      "examples": hits[:3]}
    except Exception as e:
        return repo, {"skill_files": None, "error": str(e)[:100]}

if __name__ == "__main__":
    repos = sys.argv[1:]
    with ThreadPoolExecutor(max_workers=6) as ex:
        res = dict(ex.map(tree, repos))
    try: old = json.load(open("skillscan.json"))
    except Exception: old = {}
    old.update(res)
    json.dump(old, open("skillscan.json","w"), indent=2, sort_keys=True)
    for r in repos:
        v = res[r]
        print(f"{r:48} {v.get('skill_files')} {('TRUNC' if v.get('truncated') else '')} {v.get('error','')}")
