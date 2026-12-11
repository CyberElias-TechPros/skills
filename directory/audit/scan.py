#!/usr/bin/env python3
"""Static risk scan for agent-skill repositories.

Pattern-based, offline, deliberately blunt: every hit is a lead for a human, not a
verdict. Reproducible output is the point; the rules are in RULES below.

Usage:  python3 scan.py <checkout> [<checkout> ...]
"""
import json
import os
import re
import sys
from collections import Counter

TEXT_EXT = {".sh",".bash",".zsh",".py",".js",".mjs",".cjs",".ts",".tsx",".yml",".yaml",".toml",".json",".md"}
SKIP_DIRS = {".git","node_modules","vendor","dist","build",".next","__pycache__",".venv"}
MAX_BYTES = 1_000_000

RULES = [
 ("shell-pipe-exec",  "high",   r"(curl|wget)[^\n|]{0,240}\|\s*(sudo\s+)?(ba|z)?sh\b",
  "downloads and pipes straight into a shell"),
 ("base64-exec",      "high",   r"base64\s+(-d|--decode)[^\n]{0,120}\|\s*(ba|z)?sh",
  "decodes a blob and executes it"),
 ("rm-rf-root",       "high",   r"rm\s+-[a-zA-Z]*r[a-zA-Z]*f?[a-zA-Z]*\s+(/|~|\$HOME)(\s|$|;|&|\|)",
  "recursive delete of / or $HOME"),
 ("ssh-key-access",   "high",   r"\.ssh/(id_rsa|id_ed25519|id_ecdsa|authorized_keys)|id_rsa\b|id_ed25519\b",
  "touches SSH private keys"),
 ("cloud-credentials","high",   r"\.aws/credentials|\.aws/config|\.config/gcloud|\.kube/config|\.docker/config\.json|\.netrc",
  "reads cloud or registry credentials"),
 ("keychain-access",  "high",   r"security\s+find-(generic|internet)-password|gnome-keyring",
  "reads the OS credential store"),
 ("persistence",      "high",   r"crontab\s+-|/etc/cron|LaunchAgents|LaunchDaemons|systemctl\s+enable",
  "installs persistence hooks"),
 ("tls-disabled",     "medium", r"verify\s*=\s*False|rejectUnauthorized\s*:\s*false|curl\s+-k|--insecure",
  "disables certificate verification"),
 ("env-file-read",    "medium", r"(cat|source)\s+[^\n]{0,40}\.env(\.local)?\b",
  "reads a local .env file"),
 ("token-read",       "medium", r"gh\s+auth\s+token|GITHUB_TOKEN|git\s+config[^\n]{0,40}(token|credential)",
  "reads VCS tokens or credentials"),
 ("shell-true",       "medium", r"shell\s*=\s*True",
  "subprocess with shell=True"),
 ("os-system",        "medium", r"os\.system\s*\(",
  "os.system call"),
 ("eval",             "medium", r"\beval\s*\(|\beval\s+\"|\bexec\s*\(",
  "eval/exec of a string"),
 ("chmod-777",        "medium", r"chmod\s+(-R\s+)?777",
  "world-writable permissions"),
 ("sudo",             "low",    r"\bsudo\b",
  "requires sudo"),
 ("hook-bypass",      "low",    r"--no-verify|HISTFILE=/dev/null|set\s+\+o\s+history",
  "bypasses git hooks or shell history"),
 ("child-process",    "low",    r"child_process|execSync|spawnSync",
  "spawns child processes"),
 ("network-post",     "low",    r"curl[^\n]{0,120}(-X\s*POST|--data)|fetch\([^\n]{0,80}method:\s*['\"]POST",
  "sends data to the network"),
]
COMPILED = [(rid, sev, re.compile(rx, re.I), note) for rid, sev, rx, note in RULES]

DOC_EXT = {".md",".mdx",".txt"}

def scan_file(path, rel, surface="code"):
    try:
        if os.path.getsize(path) > MAX_BYTES:
            return []
        text = open(path, encoding="utf-8", errors="ignore").read()
    except Exception:
        return []
    hits = []
    for rid, sev, rx, note in COMPILED:
        n = 0
        for m in rx.finditer(text):
            line = text.count("\n", 0, m.start()) + 1
            start = text.rfind("\n", 0, m.start()) + 1
            end = text.find("\n", m.start())
            line_text = text[start:end if end != -1 else len(text)].strip()
            hits.append({"rule": rid, "severity": sev, "surface": surface, "file": rel, "line": line,
                         "match": " ".join(m.group(0).split())[:120], "note": note,
                         "line_text": line_text[:200]})
            n += 1
            if n >= 5:
                break
    return hits

def scan_repo(root):
    files, loc, hits = Counter(), 0, []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for fn in filenames:
            ext = os.path.splitext(fn)[1].lower()
            if ext not in TEXT_EXT:
                continue
            p = os.path.join(dirpath, fn)
            if os.path.basename(p) in ("scan.py", "hygiene.py", "scan-result.json", "hygiene.csv"):
                continue
            files[ext] += 1
            try:
                loc += sum(1 for _ in open(p, encoding="utf-8", errors="ignore"))
            except Exception:
                pass
            surface = "doc" if ext in DOC_EXT else "code"
            hits.extend(scan_file(p, os.path.relpath(p, root), surface))
    code = [h for h in hits if h["surface"] == "code"]
    doc = [h for h in hits if h["surface"] == "doc"]
    return {"files": dict(files), "loc": loc, "hits": hits,
            "code_by_severity": dict(Counter(h["severity"] for h in code)),
            "doc_by_severity": dict(Counter(h["severity"] for h in doc)),
            "by_rule": dict(Counter(h["rule"] for h in hits))}

HERE = os.path.dirname(os.path.abspath(__file__))

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    fail_on_high = "--fail-on-high-code" in sys.argv
    try:
        out = json.load(open(os.path.join(HERE, "scan-result.json")))
    except Exception:
        out = {}
    failed = False
    for root in args:
        name = os.path.basename(os.path.abspath(root))
        out[name] = scan_repo(root)
        r = out[name]
        print(f"{name:45} loc={r['loc']:7} code={r['code_by_severity']} doc={r['doc_by_severity']}")
        if r["code_by_severity"].get("high"):
            failed = True
    json.dump(out, open(os.path.join(HERE, "scan-result.json"), "w"), indent=2)
    if fail_on_high and failed:
        sys.exit(1)
