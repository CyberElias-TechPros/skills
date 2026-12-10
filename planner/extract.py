"""Read the human-written planning documents into data the engine can reason over.

Nothing here decides anything: it parses MASTER.md (72 areas), GATES.md (8 gates), the atlas
CSV (85 archetypes) and the ownership matrix, and fails loudly if the source changes shape.
"""
from __future__ import annotations

import csv
import json
import os
import re
from typing import Dict, List

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PLANNING = os.path.join(ROOT, "app-planning")

FIELD_KEYS = {
    "Purpose": "purpose", "Requirement": "requirement", "Options": "options",
    "Depends on": "depends", "Risks": "risks", "Owner": "owner",
    "Evidence": "evidence", "Acceptance": "acceptance", "Lifecycle": "lifecycle",
}
LAYER_NAMES = {
    1: "Strategy and viability", 2: "Product definition and experience",
    3: "Technical and data architecture", 4: "Trust, risk and governance",
    5: "Delivery and market launch", 6: "Operations and evolution",
}


def _read(path: str) -> str:
    with open(path, encoding="utf-8") as handle:
        return handle.read()


def areas() -> List[Dict[str, object]]:
    """The 72 areas with their nine fields, layer and accountable role."""
    text = _read(os.path.join(PLANNING, "MASTER.md"))
    owner = {}
    with open(os.path.join(PLANNING, "roles", "ownership.csv"), newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            owner[row["area"]] = row

    out = []
    for block in re.split(r"\n### ", text)[1:]:
        head, _, body = block.partition("\n")
        match = re.match(r"([A-Z]\d+) · (.+?) · `([UC])`", head.strip())
        if not match:
            continue
        area_id, title, kind = match.groups()
        trigger = re.search(r"\(trigger: (.+?)\)", head)
        fields = {}
        for line in body.splitlines():
            bullet = re.match(r"- \*\*(.+?)\*\* — (.*)$", line)
            if bullet and bullet.group(1) in FIELD_KEYS:
                fields[FIELD_KEYS[bullet.group(1)]] = bullet.group(2).strip()
        record = owner.get(area_id, {})
        layer = int(record["layer"].split(" ", 1)[0]) if record.get("layer") else 1
        out.append({
            "id": area_id, "title": title, "type": kind,
            "trigger": trigger.group(1) if trigger else "",
            "layer": layer, "layerName": LAYER_NAMES[layer],
            "role": record.get("role_id", ""), "roleLabel": record.get("accountable_role", ""),
            "consulted": (record.get("consulted_ids") or "").split(),
            **{key: fields.get(key, "") for key in FIELD_KEYS.values()},
        })
    if len(out) != 72:
        raise ValueError(f"expected 72 areas in MASTER.md, parsed {len(out)}")
    return out


def gates() -> List[Dict[str, object]]:
    """The eight gates with their required evidence, tagged by the areas each row references."""
    text = _read(os.path.join(PLANNING, "GATES.md"))
    out = []
    matches = list(re.finditer(r"\n## (G\d) · (.+?)\n", text))
    for index, match in enumerate(matches):
        gate_id, title = match.group(1), match.group(2).strip()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        body = text[match.end():end]
        question = re.search(r"\*\*Question:\*\* (.+)", body)
        rows = []
        for line in body.splitlines():
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            if len(cells) != 2 or not line.strip().startswith("|"):
                continue
            required, evidence = cells
            if required.lower() in ("required", "path") or set(required) <= set("-: "):
                continue
            area_ids = re.findall(r"\b([SPTROD]\d{1,2})\b", evidence)
            rows.append({"required": required, "evidence": evidence, "areas": area_ids})
        out.append({"id": gate_id, "title": title,
                    "question": question.group(1).strip() if question else "", "rows": rows})
    if len(out) != 8:
        raise ValueError(f"expected 8 gates in GATES.md, parsed {len(out)}")
    return out


def archetypes() -> List[Dict[str, object]]:
    path = os.path.join(PLANNING, "profiles", "atlas.csv")
    out = []
    with open(path, newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            out.append({
                "family": row["family"], "name": row["archetype"],
                "complexity": row["complexity"], "assurance": row["assurance"],
                "purpose": row["purpose"], "deep_areas": row["deep_areas"].split(),
                "classic_failure": row["classic_failure"], "definition": row["definition"],
            })
    if len(out) < 80:
        raise ValueError(f"expected at least 80 archetypes, found {len(out)}")
    return out


def spec(name: str) -> dict:
    with open(os.path.join(HERE, "spec", f"{name}.json"), encoding="utf-8") as handle:
        return json.load(handle)


def bundle() -> Dict[str, object]:
    """Everything the engine and the app need, in one deterministic structure."""
    return {
        "version": 1,
        "areas": areas(),
        "gates": gates(),
        "archetypes": archetypes(),
        "questions": spec("questions")["questions"],
        "rules": spec("rules"),
    }


if __name__ == "__main__":
    data = bundle()
    print(json.dumps({key: len(value) if isinstance(value, list) else "object"
                      for key, value in data.items()}, indent=2))
