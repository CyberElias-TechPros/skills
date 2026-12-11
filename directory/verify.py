#!/usr/bin/env python3
"""Verify every repository slot in the directory against the GitHub API.

Writes directory/verification.csv (raw, date-stamped facts) and summary.json.
Run:  python3 verify.py      (needs an authenticated `gh`)
"""
import csv
import json
import subprocess
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import catalogue

PERMISSIVE = {"MIT","Apache-2.0","BSD-2-Clause","BSD-3-Clause","BSD-3-Clause-Clear","0BSD","ISC",
              "Unlicense","CC0-1.0","Zlib","Python-2.0","PSF-2.0","PostgreSQL","Artistic-2.0","WTFPL"}
WEAK = {"MPL-2.0","LGPL-2.1","LGPL-3.0","EPL-2.0","CDDL-1.0","CDDL-1.1","MS-PL"}
STRONG = {"GPL-2.0","GPL-3.0","AGPL-3.0","OSL-3.0","GPL-3.0-or-later","AGPL-3.0-or-later"}
SOURCE_AVAILABLE = {"BUSL-1.1","SSPL-1.0","Elastic-2.0","Commons-Clause","CC-BY-NC-4.0","CC-BY-NC-SA-4.0"}
DOCS = {"CC-BY-4.0","CC-BY-SA-4.0","CC-BY-3.0"}

def csv_safe(text):
    """Neutralise spreadsheet formulas in third-party text (CSV injection)."""
    text = " ".join((text or "").split())
    return "'" + text if text[:1] in ("=", "+", "-", "@", "\t", "\r") else text

def classify_licence(spdx):
    if spdx in (None, "", "none"):      return "absent"
    if spdx in PERMISSIVE:              return "permissive"
    if spdx in DOCS:                    return "docs-cc"
    if spdx in WEAK:                    return "weak-copyleft"
    if spdx in STRONG:                  return "strong-copyleft"
    if spdx in SOURCE_AVAILABLE:        return "source-available"
    if spdx in ("NOASSERTION", "other"):return "unclear"
    return "other"

def fetch(slug):
    try:
        out = subprocess.run(
            ["gh","api",f"repos/{slug}","--jq",
             '{name:.full_name,stars:.stargazers_count,lic:(.license.spdx_id // "none"),'
             'pushed:.pushed_at,created:.created_at,archived:.archived,'
             'desc:(.description // "")}'],
            capture_output=True, text=True, timeout=45)
        if out.returncode != 0:
            return slug, {"status":"not-found","note":out.stderr.strip()[:120]}
        return slug, {"status":"ok", **json.loads(out.stdout)}
    except Exception as e:
        return slug, {"status":"error","note":str(e)[:120]}

def main():
    slugs = sorted({s for _, lst in catalogue.DOMAINS.values() for s in lst})
    with ThreadPoolExecutor(max_workers=8) as ex:
        results = dict(ex.map(fetch, slugs))

    now = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    this_year = datetime.now().year
    rows = []
    for code, (label, repos) in catalogue.DOMAINS.items():
        for slug in repos:
            r = results[slug]
            ok = r["status"] == "ok"
            lic = r.get("lic","—") if ok else "—"
            cls = classify_licence(r.get("lic")) if ok else "—"
            pushed = (r.get("pushed","") or "")[:10]
            if not ok:
                health = "—"
            elif r.get("archived"):                       health = "archived"
            elif pushed[:4] and int(pushed[:4]) >= this_year-1: health = "active"
            else:                                          health = "dormant"
            rows.append({
                "domain_code": code, "domain": label, "slot": repos.index(slug)+1,
                "repo": slug, "url": f"https://github.com/{slug}",
                "exists": "yes" if ok else "no",
                "stars": r.get("stars",""), "licence": lic, "licence_class": cls,
                "last_push": pushed, "created": (r.get("created","") or "")[:10],
                "health": health, "archived": r.get("archived",""),
                "description": csv_safe(r.get("desc",""))[:160],
                "verified_on": now, "note": r.get("note",""),
            })

    with open("verification.csv","w",newline="",encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)

    uniq = {r["repo"]: r for r in rows}
    def pick(pred): return sorted(k for k,v in uniq.items() if pred(v))
    summary = {
        "verified_on": now, "slots": len(rows), "unique_repositories": len(uniq),
        "not_found": pick(lambda v: v["exists"]=="no"),
        "licence_absent": pick(lambda v: v["licence_class"]=="absent"),
        "licence_unclear": pick(lambda v: v["licence_class"]=="unclear"),
        "licence_strong_copyleft": pick(lambda v: v["licence_class"]=="strong-copyleft"),
        "licence_source_available": pick(lambda v: v["licence_class"]=="source-available"),
        "archived": pick(lambda v: v["health"]=="archived"),
        "dormant": pick(lambda v: v["health"]=="dormant"),
    }
    json.dump(summary, open("summary.json","w"), indent=2)
    for k,v in summary.items():
        print(f"{k:26} {v if not isinstance(v,list) else len(v)}")
        if isinstance(v,list) and len(v)<=15: print("   ", ", ".join(v))

if __name__ == "__main__":
    main()
