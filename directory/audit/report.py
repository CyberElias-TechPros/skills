#!/usr/bin/env python3
"""Turn scan-result.json + ruff.json into results.csv and findings.md.

Triage: a hit is a *detector* when it sits in a file that scans for the pattern, an
*instruction* when it is prose an agent might follow, and *executes* when it is code
that would actually run it. The distinction is mechanical and stated, not guessed
per row.
"""
import csv
import json
import os
import re
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
DETECTOR_NAME = re.compile(r"(scan|detect|pattern|secret|allowlist|lint|audit|guard|redact|review|check|validat)", re.I)
DETECTOR_LINE = re.compile(r"(regexp|re\.compile|re\.search|re\.match|re\.findall|pattern|allowlist|denylist|blacklist)",
                           re.I)
TEST_PATH = re.compile(r"(^|/)(tests?|__tests__|spec|fixtures?)(/|$)|\.(test|spec)\.", re.I)

def classify(hit):
    path, line = hit["file"], hit.get("line_text", "")
    if hit["surface"] == "doc":
        return "instruction"
    if TEST_PATH.search(path):
        return "test-fixture"
    if DETECTOR_LINE.search(line) or DETECTOR_NAME.search(os.path.basename(path)):
        return "detector"
    return "executes"

scan = json.load(open(os.path.join(HERE, "scan-result.json")))
ruff = json.load(open(os.path.join(HERE, "ruff.json")))

NAME_MAP = {"cfsec": "cloudflare/security-audit-skill",
            "skillsrc2-code-review": "awesome-skills/code-review-skill",
            "skillsrc2-semia": "berabuddies/Semia"}

def repo_name(dirname):
    if dirname in NAME_MAP:
        return NAME_MAP[dirname]
    return dirname.replace("_", "/", 1)

rows = []
for name, r in sorted(scan.items()):
    if name == "directory":
        continue
    cls = Counter()
    examples = []
    for h in r["hits"]:
        if h["severity"] not in ("high", "medium"):
            continue
        kind = classify(h)
        cls[(kind, h["severity"])] += 1
        if h["severity"] == "high" and len(examples) < 3:
            examples.append(f"{kind}: {h['file']}:{h['line']} ({h['rule']})")
    rr = ruff.get(name, {})
    rows.append({
        "repo": repo_name(name),
        "loc": r["loc"],
        "code_high": sum(v for (k, s), v in cls.items() if k == "executes" and s == "high"),
        "code_medium": sum(v for (k, s), v in cls.items() if k == "executes" and s == "medium"),
        "doc_high": r["doc_by_severity"].get("high", 0),
        "doc_medium": r["doc_by_severity"].get("medium", 0),
        "detector_hits": sum(v for (k, s), v in cls.items() if k in ("detector", "test-fixture")),
        "ruff_security": rr.get("security_total", ""),
        "ruff_quality": rr.get("quality_total", ""),
        "examples": " | ".join(examples),
    })

with open(os.path.join(HERE, "results.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print(f"wrote results.csv with {len(rows)} rows")
tot = Counter()
for r in rows:
    tot["loc"] += r["loc"]; tot["doc_high"] += r["doc_high"]; tot["doc_medium"] += r["doc_medium"]
    tot["code_high"] += r["code_high"]; tot["code_medium"] += r["code_medium"]; tot["detector"] += r["detector_hits"]
print(dict(tot))
