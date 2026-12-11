"""Build the installable skill pack from the 13 master skills plus the live catalogue.

Output (all generated, all committed, so a clone is installable with no build step):

    plugin/.claude-plugin/plugin.json
    plugin/skills/<domain>/SKILL.md      master skill + dated "repository pack" appendix
    plugin/commands/ask.md               /skills-directory:ask
    .claude-plugin/marketplace.json      marketplace entry pointing at plugin/

    python3 tools/build_plugin.py            # regenerate
    python3 tools/build_plugin.py --check    # fail if regeneration would change anything
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from router.data import Catalogue, load  # noqa: E402

SLUGS = {
    "PD-20": "product-discovery", "AI-20": "ai-ml-engineering", "UX-20": "ux-ui-design",
    "SEC-20": "security", "A11Y-20": "accessibility", "PRIV-20": "privacy-legal-compliance",
    "FE-20": "frontend-engineering", "QA-20": "testing-qa", "BE-20": "backend-and-apis",
    "SRE-20": "devops-sre", "DATA-20": "data-and-analytics", "GROWTH-20": "marketing-growth",
    "SUPPORT-20": "customer-support-writing",
}


def front_matter(text: str) -> tuple[dict, str]:
    match = re.match(r"---\n(.*?)\n---\n", text, re.S)
    if not match:
        raise SystemExit("master skill is missing front matter")
    meta = {}
    for line in match.group(1).splitlines():
        key, _, value = line.partition(":")
        meta[key.strip()] = value.strip()
    body = text[match.end():]
    head, _, rest = body.partition("\n")
    return meta, head + "\n" + rest


def appendix(cat: Catalogue, code: str) -> str:
    rows = cat.pack(code)
    lines = [
        "",
        "---",
        "",
        f"## Repository pack ({code}) — verified {cat.verified_on()}",
        "",
        "Twenty links, chosen by hand and checked on the date above. They are pointers, not endorsements: "
        "nothing here was executed, and no licence assumption is safe until you read the repository's own file.",
        "",
        "| # | Repository | What it is | Licence | State |",
        "|---|---|---|---|---|",
    ]
    for i, row in enumerate(rows, 1):
        licence = "NO LICENCE" if row.unlicensed else row.licence
        lines.append(f"| {i} | [{row.name}]({row.url}) | {row.resource_type} | {licence} | {row.maintenance} |")
    roles = " ".join(f"`{r}`" for r in cat.roles_for_domain(code))
    lines.append("")
    if roles:
        lines += [f"Roles that draw on this pack: {roles}.", ""]
    lines += ["Ask the whole directory with `skillrouter ask \"…\"`, or call the `search_repositories` MCP tool.", ""]
    return "\n".join(lines)


def build(check: bool = False) -> int:
    cat = load()
    plugin_dir = os.path.join(ROOT, "plugin")
    written: dict[str, str] = {}

    written[os.path.join(plugin_dir, ".claude-plugin", "plugin.json")] = json.dumps({
        "name": "skills-directory",
        "version": "1.0.0",
        "description": ("Thirteen capability skills (discovery, design, engineering, security, privacy, "
                        "delivery) each ending in a dated pack of twenty maintained repositories."),
        "author": {"name": "CyberElias TechPros", "url": "https://github.com/CyberElias-TechPros/skills"},
        "homepage": "https://github.com/CyberElias-TechPros/skills",
        "repository": "https://github.com/CyberElias-TechPros/skills",
        "license": "CC-BY-4.0",
        "keywords": ["skills", "playbook", "engineering", "security", "privacy", "accessibility"],
    }, indent=2) + "\n"

    for code, slug in SLUGS.items():
        source = os.path.join(ROOT, "skills", slug, "SKILL.md")
        with open(source, encoding="utf-8") as handle:
            meta, body = front_matter(handle.read())
        header = ("---\n"
                  f"name: {meta['name']}\n"
                  f"description: {meta['description']}\n"
                  f"license: CC-BY-4.0\n"
                  f'version: "1.0.0"\n'
                  "---\n")
        written[os.path.join(plugin_dir, "skills", slug, "SKILL.md")] = header + body + appendix(cat, code)

    written[os.path.join(plugin_dir, "commands", "ask.md")] = (
        "---\n"
        "description: Find the maintained, permissively licensed way to do something, from a dated catalogue\n"
        "argument-hint: \"what you are trying to do\"\n"
        "---\n\n"
        "Use the `search_repositories` tool (server `skillrouter`) with the argument as the query.\n"
        "Return at most five results, each with its licence and verification date, and say plainly when the\n"
        "catalogue has no answer — it holds 267 repositories, not the ecosystem.\n\n"
        "If `skillrouter` is not configured, read `directory/INDEX.md` in the skills-directory repository instead.\n")

    written[os.path.join(ROOT, ".claude-plugin", "marketplace.json")] = json.dumps({
        "name": "skills-directory",
        "owner": {"name": "CyberElias TechPros", "url": "https://github.com/CyberElias-TechPros/skills"},
        "metadata": {"description": "Capability skills with dated, licence-checked repository packs.",
                     "version": "1.0.0"},
        "plugins": [{
            "name": "skills-directory",
            "source": "./plugin",
            "description": "Thirteen capability skills, each with a dated pack of twenty maintained repositories.",
            "version": "1.0.0",
            "author": {"name": "CyberElias TechPros"},
            "homepage": "https://github.com/CyberElias-TechPros/skills",
            "license": "CC-BY-4.0",
            "keywords": ["skills", "playbook", "engineering", "security"],
        }],
    }, indent=2) + "\n"

    changed = []
    for path, content in written.items():
        os.makedirs(os.path.dirname(path), exist_ok=True)
        current = None
        if os.path.isfile(path):
            with open(path, encoding="utf-8") as handle:
                current = handle.read()
        if current != content:
            changed.append(os.path.relpath(path, ROOT))
            if not check:
                with open(path, "w", encoding="utf-8") as handle:
                    handle.write(content)
    if check:
        if changed:
            print("plugin is out of date: " + ", ".join(changed), file=sys.stderr)
            return 1
        print(f"plugin is current ({len(written)} files)")
        return 0
    print(f"wrote {len(changed)} changed of {len(written)} file(s)" if changed else f"plugin current ({len(written)} files)")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    raise SystemExit(build(check=parser.parse_args().check))
