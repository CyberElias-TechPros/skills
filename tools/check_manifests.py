"""Validate the plugin manifests: parseable JSON, required keys, sources that exist."""
from __future__ import annotations

import glob
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

REQUIRED_PLUGIN = {"name", "version", "description"}
REQUIRED_MARKETPLACE = {"name", "owner", "plugins"}


def check() -> int:
    problems = []
    paths = sorted(glob.glob(os.path.join(ROOT, ".claude-plugin", "*.json"))
                   + glob.glob(os.path.join(ROOT, "plugin", ".claude-plugin", "*.json")))
    if not paths:
        problems.append("no manifests found")
    for path in paths:
        rel = os.path.relpath(path, ROOT)
        try:
            with open(path, encoding="utf-8") as handle:
                data = json.load(handle)
        except json.JSONDecodeError as exc:
            problems.append(f"{rel}: not valid JSON ({exc})")
            continue
        required = REQUIRED_MARKETPLACE if "marketplace" in rel else REQUIRED_PLUGIN
        missing = required - set(data)
        if missing:
            problems.append(f"{rel}: missing {', '.join(sorted(missing))}")
        for plugin in data.get("plugins", []):
            source = plugin.get("source", "")
            if not source.startswith("."):
                problems.append(f"{rel}: source {source!r} is not a repository-relative path")
            elif not os.path.isdir(os.path.join(ROOT, source.lstrip("./"))):
                problems.append(f"{rel}: source {source!r} does not exist")
        print(f"{'ok  ' if not missing else 'FAIL'} {rel}")
    for problem in problems:
        print(f"  - {problem}", file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(check())
