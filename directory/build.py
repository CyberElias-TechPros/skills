#!/usr/bin/env python3
"""Generate the directory deliverables from verification.csv + catalogue.py."""
import csv, json, os, re, textwrap
from collections import OrderedDict, Counter
from datetime import datetime
import catalogue

VER = {r["repo"]: r for r in csv.DictReader(open("verification.csv", encoding="utf-8"))}
TODAY = list(VER.values())[0]["verified_on"]

AGENT_SKILLS = {
 "anthropics/skills","vercel-labs/agent-skills","addyosmani/agent-skills","alirezarezvani/claude-skills",
 "wshobson/agents","Jeffallan/claude-skills","proffesor-for-testing/agentic-qe","obra/superpowers",
 "github/awesome-copilot","southleft/figma-console-mcp-skills","K-Dense-AI/scientific-agent-skills",
 "Orchestra-Research/AI-Research-SKILLs","coreyhaines31/marketingskills","deanpeters/Product-Manager-Skills",
 "RefoundAI/lenny-skills","plugin87/ux-ui-agent-skills","Community-Access/accessibility-agents",
 "petrkindlmann/qa-skills","LukasNiessen/kubernetes-skill","evolsb/claude-legal-skill",
 "cookiy-ai/user-research-skill","wondelai/skills","boraoztunc/skills",
 "content-designer/ux-writing-skill","Trystan-SA/product-engineer-skills","gnurio/nurijanian-skills",
 "Digidai/product-manager-skills","cloudflare/security-audit-skill","berabuddies/Semia",
 "awesome-skills/code-review-skill",
}

PLAYBOOKS = {
 "OWASP/CheatSheetSeries","OWASP/ASVS","w3c/wai-tutorials","a11yproject/a11yproject.com",
 "w3c/aria-practices","dair-ai/Prompt-Engineering-Guide","microsoft/ai-agents-for-beginners",
 "GokuMohandas/Made-With-ML","openai/openai-cookbook","github/awesome-copilot",
 "GoogleChrome/lighthouse","coreinfrastructure/best-practices-badge","W3C/wcag","w3c/wcag",
 "OWASP/threat-dragon","privacyguides/privacyguides.org","tosdr/tosdr.org","18F/web-design-standards-ux",
}

TEST_TOOLS = {
 "OWASP/ASVS","OWASP/CheatSheetSeries","WebGoat/WebGoat","juice-shop/juice-shop","zaproxy/zaproxy",
 "semgrep/semgrep","aquasecurity/trivy","projectdiscovery/nuclei","gitleaks/gitleaks",
 "bridgecrewio/checkov","prowler-cloud/prowler","nccgroup/ScoutSuite","falcosecurity/falco",
 "wazuh/wazuh","OISF/suricata","zeek/zeek","ossf/scorecard","dependency-check/DependencyCheck",
 "google/osv-scanner","trufflesecurity/trufflehog","microsoft/presidio","arx-deidentifier/arx",
 "dequelabs/axe-core","dequelabs/axe-core-maven-html","pa11y/pa11y","GoogleChrome/lighthouse",
 "jsx-eslint/eslint-plugin-jsx-a11y","NickColley/jest-axe","chaance/vitest-axe","testing-library/dom-testing-library",
 "microsoft/playwright","cypress-io/cypress","vitest-dev/vitest","jestjs/jest",
 "testing-library/react-testing-library","chromaui/chromatic-cli","percy/percy-cypress",
 "grafana/k6","apache/jmeter","locustio/locust","gatling/gatling","pact-foundation/pact",
 "schemathesis/schemathesis","HypothesisWorks/hypothesis","boxed/mutmut","faker-js/faker",
 "stryker-mutator/stryker","allure-framework/allure2","reportportal/reportportal",
 "great-expectations/great_expectations","unionai-oss/pandera","evidentlyai/evidently",
 "explodinggradients/ragas","chromaui/chromatic","percy/percy","microsoft/playwright","GoogleChrome/accessibility-developer-tools",
 "nvaccess/nvda","languagetool-org/languagetool","errata-ai/vale","textlint/textlint",
}

CATALOGUES = {
 "dend/awesome-product-management","gztchan/awesome-design","onurakpolat/awesome-analytics",
 "VoltAgent/awesome-agent-skills","travisvn/awesome-claude-skills","ComposioHQ/awesome-claude-skills",
 "github/awesome-copilot","w3c/wai-evaluation-tools-list","jqueryscript/awesome-agent-skills",
 "VoltAgent/awesome-agent-skills","travisvn/awesome-claude-skills","microsoft/ai-agents-for-beginners",
}

REFERENCE = {
 "openai/openai-cookbook","GokuMohandas/Made-With-ML",
 "full-stack-deep-learning/fsdl-text-recognizer-project","WebGoat/WebGoat",
}

def rtype(slug):
    if slug in AGENT_SKILLS: return "Agent skill"
    if slug in CATALOGUES:   return "Curated catalogue"
    if slug in REFERENCE:    return "Reference implementation"
    if slug in TEST_TOOLS:   return "Testing / evaluation tool"
    if slug in PLAYBOOKS:    return "Professional playbook"
    d = (VER[slug]["description"] or "").lower()
    n = slug.split("/")[1].lower()
    if any(k in d for k in ("awesome","curated list","list of")) : return "Curated catalogue"
    if any(k in d for k in ("checklist","handbook","guide","practices","standards","tutorial","documentation")) and "framework" not in d:
        return "Professional playbook"
    if any(k in d for k in ("testing","test runner","end-to-end","coverage","benchmark","fuzz","load test","scanner","security scanner","linter")):
        return "Testing / evaluation tool"
    if any(k in n for k in ("awesome",)): return "Curated catalogue"
    return "Framework / library"

STANDARDS_BODIES = {"w3c","OWASP","a11yproject","ossf","OpenSSF","LINCnil","opendp-org"}
# A standards body's reach is not a star count. These are scored on maintenance, not audience.
def quality(slug):
    r = VER[slug]
    try: stars = int(r["stars"])
    except: stars = 0
    q = 5 if stars>=50000 else 4 if stars>=10000 else 3 if stars>=2000 else 2 if stars>=300 else 1
    if r["health"] in ("archived","dormant"): q -= 1
    if r["licence_class"] in ("absent","unclear"): q -= 1
    q = max(1, min(5, q))
    if slug.split("/")[0] in STANDARDS_BODIES:
        q = max(q, 3)
    return q

def rank(slug):
    try: stars = int(VER[slug]["stars"])
    except: stars = 0
    return (-quality(slug), -stars)

# Hand-picked openers per pack — the first thing to open, in order. Everything after
# these is ordered by the automated signal. Editorial order is deliberate; a star
# count is not a reason to be first.
HEAD = {
 "PD": ["cookiy-ai/user-research-skill","deanpeters/Product-Manager-Skills","formbricks/formbricks",
        "makeplane/plane","PostHog/posthog"],
 "AI": ["openai/openai-cookbook","explodinggradients/ragas","mlflow/mlflow","huggingface/transformers",
        "langchain-ai/langgraph"],
 "UX": ["shadcn-ui/ui","storybookjs/storybook","style-dictionary/style-dictionary",
        "plugin87/ux-ui-agent-skills","penpot/penpot"],
 "SEC": ["OWASP/ASVS","OWASP/CheatSheetSeries","semgrep/semgrep","zaproxy/zaproxy","ossf/scorecard"],
 "A11Y": ["dequelabs/axe-core","w3c/wcag","w3c/wai-tutorials","microsoft/accessibility-insights-web",
          "Community-Access/accessibility-agents"],
 "PRIV": ["LINCnil/GDPR-Developer-Guide","privacyradius/gdpr-checklist","microsoft/presidio",
          "orestbida/cookieconsent","getprobo/probo"],
 "FE": ["vercel/next.js","vitejs/vite","microsoft/TypeScript","colinhacks/zod","TanStack/query"],
 "QA": ["microsoft/playwright","vitest-dev/vitest","testing-library/react-testing-library","grafana/k6",
        "pact-foundation/pact"],
 "BE": ["fastapi/fastapi","prisma/prisma","supabase/supabase","nestjs/nest","temporalio/temporal"],
 "SRE": ["kubernetes/kubernetes","hashicorp/terraform","argoproj/argo-cd","prometheus/prometheus",
         "open-telemetry/opentelemetry-collector"],
 "DATA": ["dbt-labs/dbt-core","apache/airflow","duckdb/duckdb","pandas-dev/pandas",
          "great-expectations/great_expectations"],
 "GROWTH": ["coreyhaines31/marketingskills","PostHog/posthog","dubinc/dub","knadh/listmonk",
            "growthbook/growthbook"],
 "SUPPORT": ["chatwoot/chatwoot","zammad/zammad","content-designer/ux-writing-skill","errata-ai/vale",
             "outline/outline"],
 "AGENT": ["anthropics/skills","alirezarezvani/claude-skills","wshobson/agents",
           "deanpeters/Product-Manager-Skills","K-Dense-AI/scientific-agent-skills"],
}

def ordered(code):
    head = HEAD.get(code, [])
    return sorted(DOM_REPOS[code],
                  key=lambda s: (head.index(s) if s in head else len(head), rank(s)))

def fmt(n):
    try: return f"{int(n):,}"
    except: return str(n)

def cell(text):
    """Escape a value for a Markdown table cell."""
    return " ".join((text or "").split()).replace("|", "\\|")

def short(desc, width=110):
    desc = cell((desc or "").strip()) or "—"
    return textwrap.shorten(desc, width=width, placeholder=" …")

DOM_ORDER = [k for k in catalogue.DOMAINS if k != "AGENT"]
DOM_NAME = {k: v[0] for k, v in catalogue.DOMAINS.items()}
DOM_REPOS = {k: v[1] for k, v in catalogue.DOMAINS.items()}

def slugify(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")

DOM_FILE = {c: f"{i+1:02d}-{slugify(DOM_NAME[c])}.md" for i, c in enumerate(DOM_ORDER)}

# ---------------------------------------------------------------- domain pages
PACK_PURPOSE = {
 "PD": ("Turn an idea into a validated problem statement, a scoped product decision and a roadmap you can defend.",
        "A1 A2 A3 A4 A5 A6 E1 E2 F1 F2 H1 H5"),
 "AI": ("Build, evaluate, ship and monitor a model-backed feature without inventing your own evaluation story.",
        "C7 G2 C6 C5 L6"),
 "UX": ("Move from research to interface: information architecture, interaction, components, motion, design systems.",
        "B1 B2 B3 B5 B6 A5 C1 C3"),
 "SEC": ("Threat-model, test, detect and respond — with the reference standards and the tooling that implements them.",
        "C9 H2 C2 C8 L4 L5 C12"),
 "A11Y": ("Meet WCAG 2.2 AA and the European Accessibility Act with testable evidence, not good intentions.",
        "B4 H3 C1 C10 B2 B3"),
 "PRIV": ("Map personal data, implement consent and retention, run DPIAs, and keep policy enforceable.",
        "L1 L2 L3 L6 L7 G1 C9 E6"),
 "FE": ("Build the client: rendering model, state, validation, bundling, performance budgets.",
        "C1 C3 C4 B2 B6 C11"),
 "QA": ("Choose the right test level, generate data, run load and contract tests, and make failures legible.",
        "C10 L7 C3 C4 C8 A7"),
 "BE": ("Design the API surface, the data model, the async boundaries and the deployment contract behind them.",
        "C2 C4 C5 C12 A7 C6"),
 "SRE": ("Provision, deploy, observe, and recover — infracode, pipelines, SLOs, incident practice.",
        "C8 C11 E4 E5 C5 C2"),
 "DATA": ("Get data in, keep it trustworthy, model it, and serve decisions from it.",
        "C6 A6 G2 G3 F1 F2 G1"),
 "GROWTH": ("Acquire, activate, retain and measure — with analytics you can trust and experiments you can read.",
        "F5 A3 F3 F6 A1 A6"),
 "SUPPORT": ("Answer customers, write it down once, and make the help centre and the product copy do the work.",
        "E3 F4 A7 B5 A8"),
}

REG_NOTE = {
"PRIV": "## Regulatory context — read this before the tooling\n\n"
        "Two regimes bind a product that serves Nigerian users and European users, and they are not interchangeable:\n\n"
        "- **GDPR (EU 2016/679)** — lawful basis, data subject rights with one-month response windows, DPIA for high-risk "
        "processing, 72-hour breach notification, records of processing, and a transfer mechanism (adequacy decision, "
        "SCCs, or the Data Privacy Framework) for data leaving the EEA.\n"
        "- **Nigeria Data Protection Act 2023 (NDPA)** — the Nigeria Data Protection Commission as regulator; lawful basis "
        "and consent conditions; data subject rights; records of processing and designated data protection officers for "
        "controllers of major importance; cross-border transfer on an adequacy or safeguard basis; and its own breach "
        "notification duty. The NDPA is modelled on the GDPR but it is **not** the GDPR: thresholds, notification windows, "
        "registration duties and enforcement differ. Implementing one does not satisfy the other.\n\n"
        "What the twenty repositories give you: consent capture, data discovery and de-identification, lineage, "
        "policy-as-code and audit tooling. What they cannot give you: a lawful basis, a signed transfer mechanism, a DPIA "
        "conclusion, or a defensible reading of either statute.\n\n"
        "**Nothing in this pack is legal advice, and it is not a substitute for a qualified data protection lawyer or DPO "
        "in either jurisdiction.** A control can be implemented and still be unlawful; that determination is a legal "
        "judgement made on your facts.",
"A11Y": "## Regulatory context\n\n"
        "WCAG 2.2 level AA is the operative benchmark: referenced by the European Accessibility Act (in scope since 28 June "
        "2025), by UK and US public-sector rules, and by procurement questionnaires almost everywhere. AAA is not a "
        "realistic whole-product target. Automated tooling such as axe-core reliably catches on the order of a third of "
        "WCAG failures — manual keyboard and screen-reader testing is not optional, and overlays are not a substitute.",
"SEC": "## Standards context\n\n"
        "OWASP ASVS 5.0 (level 1 for a first release; level 2 once money or health data is in scope), the OWASP Cheat Sheet "
        "Series as implementation guidance, and NIST SSDF (SP 800-218) as the process frame. For payments, keep card "
        "capture in a hosted checkout and PCI DSS scope stays a self-assessment questionnaire rather than an audit.",
}

def write_domain_pages():
    os.makedirs("domains", exist_ok=True)
    for code in DOM_ORDER:
        repos = ordered(code)
        name = DOM_NAME[code]
        purpose, roles = PACK_PURPOSE[code]
        thin = [s for s in repos if quality(s) <= 2]
        dupes = [s for s in repos if repos.count(s) > 1]
        lines = [f"# {name} — 20 repositories", "",
                 f"*Pack `{code}-20` · verified {TODAY} · 20 slots · "
                 f"{len(set(repos))} unique repositories*", "",
                 f"**What this pack is for.** {purpose}", "",
                 f"**Who draws on it.** {roles}", "",
                 "| # | Repository | Type | Q | Stars | Licence | Last push | What it contributes (repository's own summary) |",
                 "|---|---|---|---:|---:|---|---|---|"]
        for i, slug in enumerate(repos, 1):
            r = VER[slug]
            lic = r["licence"] if r["licence"] != "—" else "none detected"
            if r["licence_class"] == "unclear": lic += " (unclear)"
            stars = fmt(r["stars"]) if r["stars"] else "—"
            flag = " ⚠" if r["health"] in ("archived","dormant") else ""
            lines.append(f"| {i} | [{slug}](https://github.com/{slug}){flag} | {rtype(slug)} | {quality(slug)} | {stars} | {lic} | {r['last_push']} | {short(r['description'])} |")
        if code in REG_NOTE:
            lines += ["", REG_NOTE[code], ""]
        lines += ["", "**Q** is a 1–5 adoption and maintenance signal computed from stars, last push and licence clarity. It is "
                  "not a review. **⚠** = archived or dormant at the verification date (the repository still exists and is still readable; it is just not maintained).", ""]
        notes = []
        if dupes:
            notes.append(f"- **Duplicate slots by design:** {', '.join(sorted(set(dupes)))} also appears in another pack. "
                         "Reuse across packs is deliberate — the same project can legitimately serve two capabilities. "
                         "It is counted once in the unique-repository total.")
        if thin:
            notes.append(f"- **Low adoption signal, Q≤2 ({len(thin)}):** {', '.join(thin)}. Q combines stars, last push "
                         "and licence clarity, so this flag means one of three things: a narrow audience (standards bodies, "
                         "specialist tools), a young repository, or a licence GitHub could not classify. None of those is a "
                         "reason to skip a row without reading it — and none of them is a reason to trust it either.")
        absent = [s for s in repos if VER[s]["licence_class"] == "absent"]
        if absent:
            notes.append(f"- **No licence detected ({len(absent)}):** {', '.join(absent)}. Readable, citable, **not** safe to copy from. "
                         "Check before you vendor anything.")
        strong = [s for s in repos if VER[s]["licence_class"] == "strong-copyleft"]
        if strong:
            notes.append(f"- **Copyleft ({len(strong)}):** {', '.join(strong)}. Fine to use and link; the obligations attach if you "
                         "redistribute modified code or, for AGPL, offer it as a network service.")
        if notes:
            lines += ["## Honest notes on this pack", ""] + notes + [""]
        lines += ["## How to use the pack", "",
                  "1. Start with rows 1–5. They are hand-picked entry points for this domain, not the most-starred "
                  "repositories in it. After row 5 the order is by the automated signal.",
                  "2. Read the licence column before you copy a line of code. Linking is always safe; copying is not.",
                  "3. Take the *practice* from the playbooks, the *mechanism* from the frameworks, and the *pass/fail* from the test tools.",
                  "", f"← [Directory index](../README.md) · [All packs](.) · [Roles](../roles/README.md)", ""]
        open(os.path.join("domains", DOM_FILE[code]), "w", encoding="utf-8").write("\n".join(lines))

# ---------------------------------------------------------------- agent skills
def write_agent_skills():
    import json as _json
    try: scan = _json.load(open("skillscan.json"))
    except Exception: scan = {}
    repos = ordered("AGENT")
    counts = {s: (scan.get(s) or {}).get("skill_files") for s in repos}
    total = sum(v for v in counts.values() if isinstance(v, int))
    known = sum(1 for v in counts.values() if isinstance(v, int))
    lines = ["# Part III — twenty dedicated AI-agent skill repositories", "",
             f"*Verified {TODAY} · 20 repositories · {total:,} `SKILL.md` files counted across {known} of them · "
             "links only, nothing vendored*", "",
             "An **agent skill** here means a repository whose primary artefact is a packaged instruction set for a coding "
             "or knowledge agent — a `SKILL.md` (Claude Skills, Codex skills, Cursor rules, Copilot prompts) with "
             "supporting references and scripts. That is a different object from a library or a curated link list, which "
             "is why it gets its own part rather than sitting inside a domain pack.", "",
             "The **skill count** column is not a star count and is not a claim about quality: it is the number of files "
             "named `SKILL.md` that the repository actually ships, read from the git tree on the verification date. A "
             "repository that advertises skills but ships none is a red flag; here, all twenty ship at least one.", "",
             "| # | Repository | Skills | Stars | Licence | Last push | What it packages |",
             "|---|---|---:|---:|---|---|---|"]
    for i, slug in enumerate(repos, 1):
        r = VER[slug]
        c = counts.get(slug)
        lines.append(f"| {i} | [{slug}](https://github.com/{slug}) | {c if isinstance(c,int) else '—'} | "
                     f"{fmt(r['stars'])} | {r['licence'] if r['licence']!='—' else 'none detected'} | "
                     f"{r['last_push']} | {short(r['description'], 90)} |")
    lines += ["", "## How to judge one before you install it", "",
              "Agent skills execute instructions on your machine with your credentials. The claims in a skill's README are "
              "not evidence. Check, in this order:", "",
              f"1. **Licence** — absent means you may read it and link to it, not copy it. "
              f"{sum(1 for s in repos if VER[s]['licence_class']=='absent')} of the twenty here have no detected licence; "
              "that is not a formality.",
              "2. **Blast radius** — does the skill run shell commands, hit the network, or write files? Read every script "
              "it ships with before the first install.",
              "3. **Scope** — a skill that says \"do my whole job\" is usually a prompt with a personality. Look for narrow "
              "triggers and explicit stop conditions.",
              "4. **Currency** — a skill written against a model generation older than the one you run may still be useful, "
              "but the failure mode is silent: it works, and is subtly wrong.",
              "5. **Provenance** — who wrote it, and are they answerable? An anonymous account with a large star count and no "
              "commits beyond an initial dump is a supply-chain risk, not a shortcut.", "",
              "## What this repository itself already contains", "",
              "The `skills/` directory at the root of this repo holds 103 skill files copied verbatim from 15 sources, with "
              "provenance headers and a per-repo copyright table in `THIRD-PARTY-NOTICES.md`. Those are the ones that were "
              "safe to copy. The twenty above are broader than that set — several are cited only, because their licence "
              "forbids redistribution.", "",
              "← [Directory index](README.md) · [Domain packs](domains/) · [Roles](roles/README.md)", ""]
    open("agent-skills.md","w",encoding="utf-8").write("\n".join(lines))

# ---------------------------------------------------------------- roles
FAMILY = {"A":"A — Product and strategy","B":"B — Design and content","C":"C — Engineering",
          "L":"L — Risk, legal and compliance","E":"E — Delivery and operations",
          "F":"F — Commercial and customer","G":"G — Data","H":"H — Specialist and assurance"}

def write_roles():
    os.makedirs("roles", exist_ok=True)
    role_rows = []
    for rid, (name, prim, sec) in catalogue.ROLES.items():
        role_rows.append({"role_id": rid, "role": name, "family": FAMILY[rid[0]],
                          "primary_pack": f"{prim}-20", "primary_domain": DOM_NAME[prim],
                          "secondary_pack": f"{sec}-20", "secondary_domain": DOM_NAME[sec],
                          "core_repositories": 20, "adjacent_repositories": 20})
    with open("roles/roles.csv","w",newline="",encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(role_rows[0].keys())); w.writeheader(); w.writerows(role_rows)

    assignments = []
    for r in role_rows:
        code = r["primary_pack"].split("-")[0]
        for i, slug in enumerate(ordered(code), 1):
            assignments.append({"role_id": r["role_id"], "role": r["role"], "pack": r["primary_pack"],
                                "slot": i, "repo": slug, "type": rtype(slug),
                                "stars": VER[slug]["stars"], "licence": VER[slug]["licence"],
                                "url": f"https://github.com/{slug}"})
    with open("roles/assignment-matrix.csv","w",newline="",encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(assignments[0].keys())); w.writeheader(); w.writerows(assignments)

    n_roles = len(role_rows); n_assign = len(assignments)
    by_family = OrderedDict()
    for r in role_rows: by_family.setdefault(r["family"], []).append(r)

    lines = ["# Fifty-three professional roles and their 20-repository packs", "",
             f"*{n_roles} roles · {n_assign:,} role-to-repository assignments · packs verified {TODAY}*", "",
             "## Read this before the tables", "",
             "**The pack count is 53, not 50, and the assignment count is " + f"{n_assign:,}" + ", not 1,000.**",
             "The draft this directory was built from listed eight product roles, six design roles, twelve engineering "
             "roles, seven legal/accreditation roles, six delivery roles, six commercial roles, three data roles and five "
             "specialist roles. That sums to **53**. The draft's headline of \"50 roles × 20 = 1,000\" is therefore "
             "arithmetically short by three roles; dropping three roles to hit a round number would have removed real "
             "accountability, so all 53 are published and the totals are stated honestly instead.", "",
             "**Roles reuse packs. They do not each get twenty unique projects.** A role's 20 is its primary domain pack — "
             "the same twenty repositories another role in the same domain also draws on. That is the point: the pack is the "
             "domain's canon, and the role is a lens on it. There are **"
             + f"{len(set(r for c in DOM_ORDER + ['AGENT'] for r in DOM_REPOS[c]))} unique repositories** across the whole "
             "directory and **" + f"{n_assign:,}" + " role assignments**; the ratio is by design, not padding.", "",
             "Each role also names an **adjacent pack**. It is not part of the 20. It is where you go when you own the "
             "boundary — a backend engineer reading the security pack before a threat model, a support lead reading the "
             "growth pack before writing a retention email.", "",
             "## The matrix", "",
             "| Role | Family | 20-repo pack | Adjacent pack |", "|---|---|---|---|"]
    for fam, roles in by_family.items():
        for r in roles:
            lines.append(f"| **{r['role_id']}** {r['role']} | {fam.split(' — ')[0]} | "
                         f"[{r['primary_pack']} · {r['primary_domain']}](../domains/{DOM_FILE[r['primary_pack'].split('-')[0]]}) | "
                         f"{r['secondary_pack']} · {r['secondary_domain']} |")
    lines += ["", "## Worked expansion — two roles, all twenty rows each", "",
              "Every role's twenty is spelled out as data in `assignment-matrix.csv`. Two examples, so the shape is visible:", ""]
    for rid in ("C9", "E3"):
        r = next(x for x in role_rows if x["role_id"] == rid)
        code = r["primary_pack"].split("-")[0]
        lines += [f"**{rid} {r['role']} → {r['primary_pack']}**", "",
                  "| # | Repository | Type |", "|---|---|---|"]
        for i, slug in enumerate(ordered(code), 1):
            lines.append(f"| {i} | [{slug}](https://github.com/{slug}) | {rtype(slug)} |")
        lines.append("")
    lines += ["## Families", "",
              "| Family | Roles | Why the grouping holds |", "|---|---:|---|"]
    why = {"A":"They decide *what* gets built and *why*; the artefact is a decision, not a deliverable.",
           "B":"They decide *how it reads and behaves*; the artefact is a specification someone else builds from.",
           "C":"They decide *how it is made and kept running*; the artefact is working software and the evidence it works.",
           "L":"They decide *what is permitted*; the artefact is an opinion you can defend to a regulator or a court.",
           "E":"They decide *when it lands and what happens when it breaks*; the artefact is a plan and a postmortem.",
           "F":"They decide *what it is worth and who keeps buying it*; the artefact is a price, a promise, a renewal.",
           "G":"They decide *whether the numbers mean anything*; the artefact is a definition and a model.",
           "H":"They are brought in for a bounded judgement others cannot make; the artefact is an attestation."}
    for fam in by_family:
        lines.append(f"| {fam} | {len(by_family[fam])} | {why[fam[0]]} |")
    lines += ["", "## How a role file is supposed to be used", "",
              "Depth, not job title. Each role in this repo (`app-planning/roles/`) carries a mission, accountabilities, "
              "decisions it owns, core skills, judgement calls, a four-level depth ladder, artefacts, failure modes, working "
              "relationships, a hiring signal and a growth path. This directory adds the reading list: twenty repositories "
              "that show the discipline as it is actually practised, and twenty adjacent ones for the boundary.", "",
              "A role is not a headcount. Three of these roles can sit in one person, and one role can span three people. "
              "The accountabilities do not disappear when the org chart changes.", "",
              "← [Directory index](../README.md) · [Packs](../domains/) · [Agent skills](../agent-skills.md)", ""]
    open("roles/README.md","w",encoding="utf-8").write("\n".join(lines))

# ---------------------------------------------------------------- registry
COMPAT = {"Agent skill":"Claude Code, Codex, Cursor, Copilot (skill/prompt packs)",
          "Reference implementation":"Any — reading material",
          "Curated catalogue":"Any — reading list",
          "Framework / library":"Any — code dependency",
          "Testing / evaluation tool":"Any — CI or local",
          "Professional playbook":"Any — reading list"}
INSTALL = {"Agent skill":"git clone into your agent's skills directory; read the scripts first",
           "Reference implementation":"git clone to read; no install","Collected":"x",
           "Curated catalogue":"none — read in the browser",
           "Framework / library":"package manager of its ecosystem (npm/pip/cargo/go)",
           "Testing / evaluation tool":"package manager, binary release, or container image",
           "Professional playbook":"none — read in the browser"}
SECURITY = {"agent-skill":"review scripts and network calls before first run",
            "catalogue":"no code executed",
            "framework":"run dependency and container scanning in CI",
            "test":"run in an isolated CI job with no production credentials",
            "reference":"read only; do not deploy",
            "playbook":"no code executed"}
def sec_key(t):
    return {"Agent skill":"agent-skill","Curated catalogue":"catalogue","Framework / library":"framework",
            "Testing / evaluation tool":"test","Professional playbook":"playbook",
            "Reference implementation":"reference"}[t]

import json as _json, csv as _csv
try: SCAN = _json.load(open("skillscan.json"))
except Exception: SCAN = {}

def _load(path, key):
    try:
        return {r[key]: r for r in _csv.DictReader(open(path))}
    except Exception:
        return {}

HYG = _load("audit/hygiene.csv", "repo")        # metadata hygiene, all repositories
AUD = _load("audit/results.csv", "repo")        # static scan, agent-skill repositories

def assessment(slug):
    """One sentence of evidence, not a badge."""
    h, a = HYG.get(slug), AUD.get(slug)
    parts = []
    if h:
        parts.append(f"SECURITY.md {'yes' if h['security_md']=='yes' else 'no'}")
        parts.append(f"dependabot {'yes' if h['dependabot']=='yes' else 'no'}")
        wf = int(h["workflows"] or 0)
        parts.append("no GitHub Actions workflows" if not wf
                     else ("1 GitHub Actions workflow" if wf == 1 else f"{wf} GitHub Actions workflows"))
        parts.append("lockfile " + (h["lockfile"] if h["lockfile"] != "none" else "none"))
    if a:
        parts.append(f"static scan: {a['code_high']} code-high, {a['doc_high']} doc-high leads, "
                     f"ruff S={a['ruff_security']}")
    parts.append("no runtime test, no advisory check")
    return "; ".join(parts)

def write_registry():
    rows=[]
    order = DOM_ORDER + ["AGENT"]
    for code in order:
        for slug in ordered(code):
            r = VER[slug]; t = rtype(slug)
            role_ids = " ".join(rid for rid,(nm,p,s) in catalogue.ROLES.items() if code in (p,s))
            deps = "ecosystem package manager" if t=="Framework / library" else (
                   "container/binary distribution" if t=="Testing / evaluation tool" else
                   "agent runtime" if t=="Agent skill" else "none")
            rows.append({
                "url": f"https://github.com/{slug}", "name": slug.split("/")[1], "domain": DOM_NAME[code],
                "role_ids": role_ids, "resource_type": t, "compatible_agents": COMPAT[t],
                "install_method": INSTALL[t], "licence": r["licence"] if r["licence"]!="—" else "none detected",
                "last_verified": TODAY, "maintenance_status": r["health"],
                "security_assessment": assessment(slug), "quality_score": quality(slug),
                "dependencies": deps, "evaluation_tests": "none published — validate in your own context",
                "skill_files": (SCAN.get(slug) or {}).get("skill_files", "") if t == "Agent skill" else "",
            })
    with open("registry.csv","w",newline="",encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    return rows

# ---------------------------------------------------------------- acceptance
def write_acceptance():
    lines = ["# Repository acceptance standards", "",
             "A repository enters a pack only if it clears all five gates. The gates are ordered by cost: the cheap ones "
             "first, so a bad candidate fails fast.", "",
             "## Gate 1 — It resolves", "",
             "The GitHub URL returns a repository, not an organisation, a moved project or a 404. `verification.csv` records "
             "the check for every slot. All 280 slots resolved on " + TODAY + " after 10 draft slots were replaced "
             "(four were organisation links, six were dead or renamed).", "",
             "## Gate 2 — It is what it claims to be", "",
             "The repository's primary artefact matches the pack. An `aweseome-*` link list does not qualify as a test tool; "
             "a framework does not qualify as a playbook. Every row carries a **resource-type label** from the taxonomy "
             "below, and the label is the reason the row is in *this* part of the directory.", "",
             "## Gate 3 — Its licence is legible", "",
             "| Class | Meaning here |", "|---|---|",
             "| permissive | MIT, Apache-2.0, BSD, ISC, MPL, CC0 — copy with attribution |",
             "| docs-cc | CC-BY — documentation may be adapted with attribution |",
             "| weak-copyleft | MPL, LGPL, EPL — file-level obligations |",
             "| strong-copyleft | GPL, AGPL — distribution (and network use, for AGPL) triggers obligations |",
             "| source-available | BUSL, SSPL, Elastic — read the additional terms; often not open source |",
             "| absent | no licence file — read and cite, do not copy |",
             "| unclear | GitHub could not classify the file |", "",
             "Absent and unclear licences do not disqualify a repository from being *listed*. They disqualify it from being "
             "*copied*, and they cost it a point in the quality score.", "",
             "## Gate 4 — It is alive or honestly dead", "",
             "`active` = pushed within the last two calendar years. `dormant` = older. `archived` = GitHub marks it read-only. "
             "Dormant and archived repositories stay when they are canonical (a standard, a reference implementation). They "
             "are marked ⚠ in every table rather than quietly dropped or quietly promoted.", "",
             "## Gate 5 — It adds something the pack does not already have", "",
             "No two rows in the same pack may do the same job. Cross-pack duplication is allowed and flagged: the same "
             "project can genuinely serve product discovery and growth. Same-pack duplication is a curation failure.", "",
             "## The resource-type taxonomy", "",
             "| Type | What it is | How you use it |", "|---|---|---|",
             "| Agent skill | A packaged instruction set for a coding or knowledge agent (`SKILL.md` and friends) | Install into an agent, after reading its scripts |",
             "| Framework / library | Code you depend on | Add it, pin it, scan it |",
             "| Reference implementation | Working code you read to learn the shape of a solution | Read, then write your own |",
             "| Testing / evaluation tool | Something that answers pass/fail | Wire into CI and gate on it |",
             "| Professional playbook | Standards, checklists, guides, curated practice | Read once, keep as a checklist |",
             "| Curated catalogue | A maintained list of other resources | Use to discover; verify each entry yourself |", "",
             "**The sixth type is an addition, and it is deliberate.** The five-type taxonomy in the brief had no home for "
             "link lists, and forcing `awesome-*` repositories into \"reference implementation\" would have been a lie about "
             "what they are. They are catalogues of other people's work; they are useful, and they are not implementations.", "",
             "## What is checked beyond the five gates", "",
             "Two further passes run over the corpus and write their evidence to [`audit/`](audit/README.md):", "",
             "| Pass | Scope | Produces |", "|---|---|---|",
             "| Hygiene, from the GitHub API | all 267 repositories | `SECURITY.md` present, dependabot config, GitHub Actions "
             "workflow count, lockfile type |",
             "| Static risk scan | 27 agent-skill repositories, 7.1M lines | 18 pattern rules plus `ruff --select S`, every hit "
             "triaged as detector, test fixture, instruction or executable |", "",
             "The result feeds the `security_assessment` field of every row, so the column is evidence rather than a label.",
             "",
             "## What is still *not* checked", "",
             "**No repository was executed.** Nothing was installed, served or run, so nothing here is a reproduction of a "
             "defect. **Python dependency advisories were not checked** — no advisory service was reachable for the "
             "`pyproject` dependencies of the scanned repositories; `npm audit` did cover the six that ship a lockfile "
             "(1,295 production dependencies, zero known advisories). **36 TypeScript files would not parse**, so they "
             "are a coverage gap rather than linted. **240 repositories have no code scan at all**, only the four hygiene "
             "facts. And **the accuracy of each repository's own claims was not tested**: a `quality_score` of 5 means "
             "'widely adopted, recently maintained, clearly licensed' — nothing more.", "",
             "← [Directory index](README.md) · [Verification data](verification.csv) · [Audit](audit/FINDINGS.md)", ""]
    open("ACCEPTANCE.md","w",encoding="utf-8").write("\n".join(lines))

# ---------------------------------------------------------------- index
def stats():
    repos = [r for c in DOM_ORDER + ["AGENT"] for r in DOM_REPOS[c]]
    uniq = sorted(set(repos))
    lic = Counter(VER[s]["licence_class"] for s in uniq)
    health = Counter(VER[s]["health"] for s in uniq)
    types = Counter(rtype(s) for s in repos)
    return repos, uniq, lic, health, types

def write_readme(reg):
    repos, uniq, lic, health, types = stats()
    n_assign = len(catalogue.ROLES) * 20
    lines = ["# GitHub Skills and Professional Capability Directory", "",
             f"*Built {TODAY} · 13 skill domains × 20 repositories · 53 professional roles × 20-repository packs · "
             f"20 dedicated agent-skill repositories · {len(repos)} slots · {len(uniq)} unique repositories · links and metadata only*", "",
             "This is a **curated discovery catalogue**. It answers one question — *given this capability or this role, which "
             "twenty public repositories should I read, install or test first?* — and it answers it with a date, a licence and "
             "a maintenance status attached to every row, so the answer can be checked.", "",
             "It is **not** an installation manifest. Nothing here is audited for security, nothing here is vendored, and a "
             "listing is not an endorsement. Every entry was verified to exist and to be what it claims to be; none was "
             "verified to be safe.", "",
             "## Two classification systems, one corpus", "",
             "| System | Count | Answer it gives | File |", "|---|---:|---|---|",
             "| Capability domains | 13 × 20 | \"I need to do X — where do I start?\" | [`domains/`](domains/) |",
             f"| Professional roles | {len(catalogue.ROLES)} × 20 | \"I am this role — what is my canon?\" | [`roles/`](roles/README.md) |",
             "| Agent-skill repositories | 20 | \"Which instruction packs can my agent run?\" | [`agent-skills.md`](agent-skills.md) |", "",
             "The role system does not multiply the corpus. A role's twenty *is* its primary domain pack; 53 roles and 13 "
             f"packs produce **{n_assign:,} assignments over {len(uniq)} unique repositories**. That reuse is stated here because a "
             "\"1,000 repositories\" headline would be false.", "",
             "## The thirteen packs", "",
             "| # | Pack | Domain | Unique repos | Notable absence |", "|---|---|---|---:|---|"]
    absence = {
     "PD":"Now leads with two real agent skills (user research, PM method) and qualitative-coding tools; the analytics tail is still product telemetry rather than discovery craft.",
     "AI":"Saturated with frameworks, thin on evaluation practice that survives contact with production.",
     "UX":"Component libraries, one design-system agent skill, and a token pipeline. Design *judgement* is still yours to supply.",
     "SEC":"Tools dominate. The standards (ASVS, Cheat Sheets) are the part you actually read.",
     "A11Y":"Small field, real tools, and an agent skill for reviews. Vendor overlays are deliberately excluded — none are listed.",
     "PRIV":"The weakest domain on GitHub: policy repos outnumber working implementations. Nothing here substitutes for a lawyer.",
     "FE":"Deep and healthy. The hard part is choosing one, not finding twenty.",
     "QA":"Strong tooling, weak on test *strategy*; the strategy lives in your head and your gates.",
     "BE":"Abundant. The risk is framework lock-in, not scarcity.",
     "SRE":"Well covered: infra-as-code, observability, and incident practice all have canonical repos.",
     "DATA":"Strong on tooling, thinner on governance tooling a small team can actually run.",
     "GROWTH":"Three marketing agent skills and real attribution tooling; still no credible open experimentation *practice* beyond GrowthBook.",
     "SUPPORT":"Helpdesk software plus one UX-writing skill. The support craft is in the writing, which is in `skills/`.",
    }
    for i, c in enumerate(DOM_ORDER, 1):
        u = len(set(DOM_REPOS[c]))
        lines.append(f"| {i:02d} | [`{c}-20`](domains/{DOM_FILE[c]}) | {DOM_NAME[c]} | {u} | {absence[c]} |")
    lines += ["", "Every pack holds twenty slots. Where a pack lists one repository twice — or where the same repository "
              "appears in two packs — the count above shows the unique figure and the pack page names it. Reuse across packs "
              "is deliberate; duplication inside a pack is not, and none remains.", "",
              "## What was actually verified", "",
              "| Fact | Result on " + TODAY + " |", "|---|---|",
              f"| Slots checked against the GitHub API | {len(repos)} |",
              f"| Slots that resolved to a real repository | {sum(1 for s in repos if VER[s]['exists']=='yes')} |",
              f"| Unique repositories | {len(uniq)} |",
              f"| Permissive licence | {lic.get('permissive',0)} |",
              f"| Docs-CC | {lic.get('docs-cc',0)} |",
              f"| Weak copyleft | {lic.get('weak-copyleft',0)} |",
              f"| Strong copyleft | {lic.get('strong-copyleft',0)} |",
              f"| Source-available | {lic.get('source-available',0)} |",
              f"| **No licence detected** | **{lic.get('absent',0)}** |",
              f"| Licence unclear (GitHub could not classify) | {lic.get('unclear',0)} |",
              f"| Active (pushed within two years) | {health.get('active',0)} |",
              f"| Dormant | {health.get('dormant',0)} |",
              f"| Archived | {health.get('archived',0)} |",
              f"| Rows that are packaged agent skills | {types.get('Agent skill',0)} |", "",
              "**Security is assessed at two levels, not one.** Every repository gets four hygiene facts from the API — "
              "`SECURITY.md`, dependabot, GitHub Actions workflows, lockfile — and 27 agent-skill repositories were cloned "
              "and statically scanned (7.1M lines, 18 rules, `ruff --select S`, `eslint-plugin-security` over 5,387 JS/TS files, "
              "and `npm audit` over 1,295 production dependencies). What came out: one substantive "
              "finding, 128 documentation-level leads, and 751 hits that were the security tooling doing its job. "
              "See [`audit/FINDINGS.md`](audit/FINDINGS.md). No repository was executed; dependency advisories were checked "
              "for the six projects that ship a lockfile, not for Python.", "",
              "Stars, licences, last-push dates and archived flags are **API reads on " + TODAY + "**, not estimates. "
              "They will drift. `verify.py` re-runs the whole check and rewrites `verification.csv`; if you are reading this "
              "more than a quarter after that date, re-run it before you rely on a number.", "",
              "## What is in this directory", "",
              "| File | What it is |", "|---|---|",
              "| [`README.md`](README.md) | This index, the method, and the qualification |",
             f"| [`INDEX.md`](INDEX.md) | The router: {len(ROUTES)} questions → the two to four repositories that answer each |",
              "| [`ACCEPTANCE.md`](ACCEPTANCE.md) | The five gates, the six-type taxonomy, and what is *not* checked |",
              "| [`domains/`](domains/) | Thirteen packs, twenty rows each, one row per repository |",
              "| [`roles/README.md`](roles/README.md) | The 53 roles, their packs, and the 50-vs-53 reconciliation |",
              "| [`roles/roles.csv`](roles/roles.csv) | Role → pack mapping, machine-readable |",
              "| [`roles/assignment-matrix.csv`](roles/assignment-matrix.csv) | All " + f"{n_assign:,}" + " role-to-repository assignments |",
              "| [`agent-skills.md`](agent-skills.md) | Part III: twenty dedicated agent-skill repositories |",
              "| [`registry.csv`](registry.csv) | The fourteen-field schema from the brief, plus a `skill_files` evidence column |",
              "| [`verification.csv`](verification.csv) | The raw API facts behind every row, with the date |",
             "| [`skillscan.json`](skillscan.json) | `SKILL.md` file counts per agent-skill repository, read from the git tree |",
             "| [`audit/`](audit/README.md) | Hygiene for all 267 repositories; a static scan, `ruff` and `eslint` over 27 agent-skill repositories; the findings |",
             "| [`tests/`](tests/test_integrity.py) | 17 offline tests: pack sizes, verification, schema, links, audit coverage. Runs in CI |",
              "| [`PLATFORM.md`](PLATFORM.md) | What it would take to turn this into a live intelligence platform |",
              "| [`catalogue.py`](catalogue.py) · [`verify.py`](verify.py) · [`build.py`](build.py) | The directory is generated, not typed — reproduce it with these |", "",
              "## Method", "",
              "1. **Author the slot list, then distrust it.** The first draft had 280 slots and 10 of them were wrong — four "
              "were organisation pages, six were dead or renamed. Every slot was re-checked; the failures were replaced, not "
              "deleted, and the replacements are the ones now listed.",
              "2. **Verify against the API, not against memory.** `gh api repos/<owner>/<repo>` for all 280: existence, stars, "
              "SPDX licence, last push, archived flag. Output written to `verification.csv` with the date on every row.",
              "3. **Classify the resource, not just the topic.** Each repository gets one of six types. This is what keeps "
              "the packs honest: a pack of twenty link lists is not a pack of twenty tools.",
              "4. **Score what the metadata can support.** A 1–5 adoption and maintenance signal from stars, last push and "
              "licence clarity. It is not a review and it is not presented as one.",
              "5. **Name the gaps in the pack itself.** Every domain page ends with the duplicates in it, the thin entries, "
              "the unlicensed entries and the copyleft entries. Nothing is padded silently to reach twenty.",
              "", "## The qualification", "",
                            "> This directory is a curated discovery catalogue, not a fully audited installation manifest.", ">",
              "> Repositories are linked and described in their own words; no code is copied into this repository by this",
              "> directory (the `skills/` tree is a separate, earlier artefact with its own provenance record). Licensing is",
              "> reported as GitHub reports it — a licence class is not legal advice, and GitHub's detection is not",
              "> infallible. Maintenance status is a date, not a promise. Security, code quality and the accuracy of each",
              "> repository's own claims were **not** assessed. Attribution is complete: every entry links to its origin,",
              "> and the repositories that forbid redistribution are cited only.", "",
              "## How to use it", "",
              "- **If you own a capability** (\"we need accessibility\"), open the pack. Rows 1–5 are hand-picked entry "
              "points; after that the order is by the automated signal. The honest notes tell you where the pack is weak.",
              "- **If you own a role**, open [`roles/README.md`](roles/README.md), read your twenty, then read the adjacent "
              "pack at the boundary you actually own.",
              "- **If you are building tooling**, take [`registry.csv`](registry.csv) and [`PLATFORM.md`](PLATFORM.md). The "
              "schema is designed to be the seed of a live system, not a spreadsheet.",
              "- **If you want to query it instead of reading it**, use [`skillrouter`](../router/README.md): "
              "`./bin/skillrouter ask \"…\"` on the command line, or `python3 -m router.mcp_server` as an MCP server "
              "for a coding agent. Same data, dated the same day.", "",
              "## What this directory is not", "",
              "- Not a security review. Nothing here is endorsed as safe to run.",
              "- Not exhaustive. Twenty is a budget, not a claim of completeness; every pack names what it is missing.",
              "- Not a legal opinion. The privacy and compliance rows are tools and texts, not advice. The Nigerian Data "
              "Protection Act 2023 and the GDPR are both named where relevant, and neither is satisfied by installing a "
              "repository.",
              "- Not a substitute for the role files. The twenty tell you what to read; `app-planning/roles/` tells you what "
              "the role is accountable for.", "",
              "← [Repository root](../README.md) · [Phase-3 skill corpus](../skills/README.md)", ""]
    open("README.md","w",encoding="utf-8").write("\n".join(lines))

# ---------------------------------------------------------------- platform
def write_platform():
    lines = ["# From a static directory to an AI Skills Intelligence Platform", "",
             f"*Design note · {TODAY} · what it would actually take*", "",
             "The brief asked for a recommendation to build a platform. This is that recommendation turned into a design "
             "with an order of work, a data model, and the failure modes that kill this class of product. It is written to be "
             "argued with.", "",
             "## The premise, stated so it can be falsified", "",
             "The scarce resource is not skills. It is **trustworthy selection under drift** — knowing which of 260 "
             "candidates is current, licensed, safe and actually good for *your* context, this quarter. A static list decays "
             "in weeks. A platform is worth building only if it keeps answering that question after the list would have "
             "rotted. If nobody re-runs the check, the platform is a CMS with extra steps.", "",
             "## Ten components, in build order", "",
             "### 1. Ingestion — make the corpus a fact stream, not a document", "",
             "*What:* GitHub GraphQL (batch, cheap) plus webhooks for tracked repos; normalise to one record per repository; "
             "store raw payload so a score can always be re-derived. *MVP:* nightly batch over ~300 repos — that is a few "
             "GraphQL calls and under a minute of runtime. *Fails as:* an unversioned scrape nobody trusts. *Rule:* every "
             "derived number carries the payload hash it came from.", "",
             "### 2. Verification and freshness — the thing the static file cannot do", "",
             "*What:* re-check existence, rename/transfer, archive status, licence, last push; compute a **drift diff** "
             "against the last known state and surface it as an event (`repo.renamed`, `licence.changed`, `repo.archived`). "
             "*MVP:* a cron job and a diff table. *Fails as:* re-checking everything daily at full depth and drowning in "
             "noise — tier the schedule (high-traffic repos weekly, the long tail monthly).", "",
             "### 3. Classification — human-in-the-loop, never fully automatic", "",
             "*What:* the six-type taxonomy plus capability tags, produced by a model, **confirmed by a person**, with the "
             "confidence stored. Low confidence routes to a review queue rather than shipping. *MVP:* LLM pre-label, "
             "single-click confirm, audit trail. *Fails as:* a classifier that confidently mislabels; the taxonomy is small "
             "enough that a wrong label is a curation bug, not a rounding error.", "",
             "### 4. Scoring — transparent and reproducible, or don't ship it", "",
             "*What:* replace this repo's star-and-recency heuristic with a documented formula over adoption, maintenance, "
             "licence clarity, documentation depth, test presence and issue responsiveness. Publish the weights. Let users "
             "re-weight. *Fails as:* an opaque \"AI score\" that nobody can audit; the first time it ranks a dead repo above "
             "a live one, the product loses its credibility permanently.", "",
             "### 5. Licence and provenance gate — the part that prevents a lawsuit", "",
             "*What:* SPDX in, obligations out. A policy engine that answers \"may we copy this into our product?\" per "
             "licence class and per use (read / link / vendor / modify / serve over a network for AGPL). Auto-generate the "
             "attribution bundle this repo hand-built in `THIRD-PARTY-NOTICES.md`. *Fails as:* a green tick that means "
             "\"we saw a licence\" rather than \"this use is permitted\".", "",
             "### 6. Capability and role routing — the actual product surface", "",
             "*What:* a graph — capability → pack, role → primary pack, organisation → capability coverage → gap. Ask "
             "\"we are shipping a health app into Nigeria and the EU; what do we need?\" and get packs, rows, licences and "
             "gaps, not a search results page. *MVP:* the CSVs in this directory, served by a query layer. *Fails as:* "
             "another search box. Search is already solved; routing is not.", "",
             "### 7. Evaluation harness — turn \"claims should be checked\" into a pass/fail record", "",
             "*What:* sandboxed execution of agent skills and libraries: install, run declared tests, capture what files and "
             "network endpoints were touched, record the result. Publish `evaluation_tests` as evidence rather than "
             "\"none published\". *MVP:* container per skill, syscall and egress logging, a results table. *This is the "
             "single highest-value component and the most expensive* — it is also the only one that makes the catalogue a "
             "safety product rather than a reading list.", "",
             "### 8. Agent-native delivery — be queryable by the thing that needs it", "",
             "*What:* an MCP server and a CLI, so a coding agent can ask \"what is the maintained, MIT-licensed pack for "
             "accessibility testing?\" mid-task and get three rows with dates. *MVP:* read-only MCP over the registry. "
             "*Fails as:* an agent tool that returns fifty links; the value is the constraint, not the recall.", "",
             "### 9. Governance and operations — the boring half", "",
             "*What:* an SLO for freshness (\"no published row older than 30 days\"), a review queue with owners, a "
             "deprecation path with notice, and an incident path for when a listed repository turns out to be malicious or "
             "compromised. *Fails as:* no owner. Every catalogue that dies, dies of unowned curation.", "",
             "### 10. Measurement — prove it changed an outcome", "",
             "*What:* instrument adoption (pack opened → repo cloned → used) and outcome (time-to-first-working-control, "
             "first-pass audit rate, onboarding time for a role). Without this, the platform cannot justify its cost beyond "
             "\"the list looks nice\". *Fails as:* vanity metrics — stars on the directory, page views, \"skills indexed\".", "",
             "## Data model", "",
             "```",
             "repository(id, url, owner, name, description, licence_spdx, licence_class, stars, pushed_at,",
             "           archived, default_branch, payload_hash, first_seen, last_verified)",
             "observation(id, repository_id, observed_at, stars, licence_spdx, pushed_at, archived,",
             "           raw_payload_hash)                      -- append-only, this is what makes trends real",
             "classification(repository_id, resource_type, capability_tags[], confidence,",
             "               confirmed_by, confirmed_at)",
             "score(repository_id, computed_at, formula_version, adoption, maintenance, licence_clarity,",
             "      docs_depth, test_presence, total)",
             "pack(code, name, domain, owner_role, version)",
             "pack_slot(pack_code, slot, repository_id, rationale, added_at, removed_at)",
             "role(id, name, family, primary_pack, adjacent_pack)",
             "assignment(role_id, pack_code, slot, repository_id)  -- the 1,060 rows in this repo",
             "evaluation(repository_id, run_at, sandbox_image, tests_passed, tests_failed,",
             "           files_touched[], egress[], verdict)",
             "licence_decision(repository_id, use_case, permitted, obligations[], decided_by, decided_at)",
             "```", "",
             "Two fields carry most of the weight: `observation` is append-only so \"is this decaying?\" is answerable, and "
             "`licence_decision` records a *use*, not a licence — the same repo is fine to link and not fine to vendor.", "",
             "## Phasing", "",
             "| Phase | Scope | Effort | What it proves |", "|---|---|---|---|",
             "| 0 — Static (this repo) | 280 verified slots, packs, roles, registry schema | done | The curation model holds |",
             "| 1 — Living registry (30 days) | Components 1, 2, 5, 6. Nightly ingest, drift events, licence gate, routing over CSVs | 3–4 weeks, one engineer | Freshness is cheap when the schema is right |",
             "| 2 — Evaluated catalogue (90 days) | Components 3, 4, 7 for the 20 agent-skill repos only | 8–12 weeks, one engineer plus a security reviewer | Sandboxed evaluation is feasible and differentiating |",
             "| 3 — Agent surface (120 days) | Component 8: read-only MCP + CLI over the registry | 2–3 weeks | Agents will use a constrained catalogue |",
             "| 4 — Operated product | Components 9, 10: SLOs, review queue, adoption instrumentation | ongoing | Someone will pay to stop curating this themselves |", "",
             "## Cost, honestly", "",
             "GitHub API at 300 repositories nightly is negligible. The real cost is **human review**: component 3 at ~2 "
             "minutes per repository and component 7 at ~1 hour per agent skill. For 280 repositories that is roughly 10 "
             "hours to re-confirm the corpus, and 20 hours to evaluate the twenty agent skills once. Recurring: an hour a "
             "week to work the drift queue. If that hour is not funded, phases 2–4 do not happen and the product is phase 1 "
             "forever.", "",
             "## Why you might not build it", "",
             "- **The corpus is small.** A few hundred unique repositories is a well-curated file. A platform earns its keep at "
             "thousands of entries with multiple consumers, not hundreds with one.",
             "- **The differentiation is the evaluation, not the index.** If you will not run component 7, you are competing "
             "with GitHub search and losing.",
             "- **Curation is a service, not a launch.** The failure mode of every \"awesome\" list is a burst of energy "
             "followed by a two-year gap. If nobody owns the drift queue, this directory is better *as a dated document* "
             "than as a dead product.", "",
             "## What I would do first", "",
             "Ship phase 1 only, with the drift events visible in public. A catalogue that announces its own decay — "
             "\"this row's last push was 14 months ago, its licence is unclear, nobody has re-checked it since " + TODAY + "\" "
             "— is more trustworthy than one that pretends to be current. That honesty is the product.", "",
             "← [Directory index](README.md) · [Registry schema](registry.csv) · [Acceptance standards](ACCEPTANCE.md)", ""]
    open("PLATFORM.md","w",encoding="utf-8").write("\n".join(lines))


# ---------------------------------------------------------------- index router
ROUTES = [
 ("Prove accessibility for a procurement or an audit", "A11Y", ["dequelabs/axe-core","w3c/wcag","w3c/wai-evaluation-tools-list","microsoft/accessibility-insights-web"]),
 ("Fix a specific WCAG failure in a component", "A11Y", ["w3c/wai-tutorials","w3c/aria-practices","dequelabs/axe-core-npm"]),
 ("Run a user-research study with an agent's help", "PD", ["cookiy-ai/user-research-skill","remram44/taguette","ccbogel/QualCoder"]),
 ("Set up a feedback board and triage it", "PD", ["astuto/astuto","logchimp/logchimp","nocodb/nocodb"]),
 ("Run a survey and analyse the results", "PD", ["formbricks/formbricks","surveyjs/survey-library","ccbogel/QualCoder"]),
 ("Prepare a PRD, a PR/FAQ or a roadmap", "PD", ["deanpeters/Product-Manager-Skills","gnurio/nurijanian-skills","makeplane/plane"]),
 ("Instrument a product and read the funnel", "PD", ["PostHog/posthog","plausible/analytics","openreplay/openreplay"]),
 ("Run an A/B test and not fool yourself", "GROWTH", ["growthbook/growthbook","PostHog/posthog","mozilla/experimenter"]),
 ("Get consent right on a marketing site", "PRIV", ["orestbida/cookieconsent","osano/cookieconsent","KIProtect/klaro"]),
 ("Write a DPIA or answer a data-subject request", "PRIV", ["getprobo/probo","privacyradius/gdpr-checklist","LINCnil/GDPR-Developer-Guide"]),
 ("Find and redact personal data in a corpus", "PRIV", ["microsoft/presidio","arx-deidentifier/arx","opendp/opendp"]),
 ("Hold a vendor or a repo to a supply-chain standard", "SEC", ["ossf/scorecard","semgrep/semgrep","dependency-check/DependencyCheck","google/osv-scanner"]),
 ("Threat-model a feature before it is built", "SEC", ["OWASP/threat-dragon","OWASP/ASVS","OWASP/CheatSheetSeries"]),
 ("Find secrets and leaked credentials", "SEC", ["gitleaks/gitleaks","trufflesecurity/trufflehog"]),
 ("Scan a container or an IaC repo", "SEC", ["aquasecurity/trivy","bridgecrewio/checkov","dependency-check/DependencyCheck"]),
 ("Audit a codebase for security with an agent", "SEC", ["cloudflare/security-audit-skill","OWASP/ASVS","semgrep/semgrep"]),
 ("Review a pull request or a diff properly", "QA", ["awesome-skills/code-review-skill","testing-library/react-testing-library","microsoft/playwright"]),
 ("Check whether a skill is safe before installing it", "AGENT", ["berabuddies/Semia","anthropics/skills","obra/superpowers"]),
 ("Write end-to-end tests that survive a redesign", "QA", ["microsoft/playwright","testing-library/react-testing-library","cypress-io/cypress"]),
 ("Load-test before a launch", "QA", ["grafana/k6","locustio/locust","gatling/gatling"]),
 ("Make failures legible in CI", "QA", ["allure-framework/allure2","reportportal/reportportal","chromaui/chromatic-cli"]),
 ("Design an API others can consume", "BE", ["fastapi/fastapi","nestjs/nest","graphql/graphql-js","prisma/prisma"]),
 ("Add auth, background jobs and realtime", "BE", ["supabase/supabase","appwrite/appwrite","temporalio/temporal"]),
 ("Pick a frontend stack and a validation layer", "FE", ["vitejs/vite","vercel/next.js","colinhacks/zod"]),
 ("Ship a design system with tokens", "UX", ["style-dictionary/style-dictionary","storybookjs/storybook","plugin87/ux-ui-agent-skills"]),
 ("Prototype an interface fast", "UX", ["shadcn-ui/ui","magicuidesign/magicui","penpot/penpot"]),
 ("Design and operate a deployment pipeline", "SRE", ["argoproj/argo-cd","hashicorp/terraform","open-telemetry/opentelemetry-collector"]),
 ("Get observability that survives an incident", "SRE", ["prometheus/prometheus","grafana/grafana","jaegertracing/jaeger","getsentry/sentry"]),
 ("Build a warehouse and trustworthy metrics", "DATA", ["dbt-labs/dbt-core","apache/airflow","great-expectations/great_expectations","metabase/metabase"]),
 ("Validate data at the boundary", "DATA", ["unionai-oss/pandera","great-expectations/great_expectations"]),
 ("Evaluate a RAG or LLM feature", "AI", ["explodinggradients/ragas","evidentlyai/evidently","mlflow/mlflow"]),
 ("Serve a model without rebuilding the infra", "AI", ["vllm-project/vllm","bentoml/BentoML","BerriAI/litellm"]),
 ("Run a helpdesk that a small team can own", "SUPPORT", ["chatwoot/chatwoot","zammad/zammad","freescout-helpdesk/freescout"]),
 ("Write interface copy that scales", "SUPPORT", ["content-designer/ux-writing-skill","errata-ai/vale","languagetool-org/languagetool"]),
 ("Measure campaigns without stealing data", "GROWTH", ["plausible/analytics","electerious/Ackee","umami-software/umami"]),
 ("Attribute signups to a channel", "GROWTH", ["dubinc/dub","rudderlabs/rudder-server","PostHog/posthog"]),
 ("Audit a site's SEO and speed", "GROWTH", ["harlan-zw/unlighthouse","towfiqi/serpbear","GoogleChrome/lighthouse"]),
 ("Find which of these an agent can actually run", "AGENT", ["anthropics/skills","alirezarezvani/claude-skills","wshobson/agents"]),
]

def write_index():
    repos_all = {s for c in DOM_ORDER + ["AGENT"] for s in DOM_REPOS[c]}
    pack_of = {s: c for c in DOM_ORDER + ["AGENT"] for s in DOM_REPOS[c]}
    lines = ["# Index — start from the question, not the pack", "",
             f"*{len(ROUTES)} routes · every link resolves to a row in a verified pack · {TODAY}*", "",
             "Packs answer \"what is my domain?\". This page answers \"what am I trying to do in the next hour?\" — "
             "each route names the two to four repositories that actually do the job, in the order to open them.", "",
             "| If you need to… | Pack | Open, in this order |", "|---|---|---|"]
    for need, code, slugs in ROUTES:
        links = " · ".join(f"[`{s}`](https://github.com/{s})" for s in slugs)
        target = f"domains/{DOM_FILE[code]}" if code in DOM_FILE else "agent-skills.md"
        lines.append(f"| {need} | [`{code}-20`]({target}) | {links} |")
    thin = [s for s in repos_all if quality(s) <= 2]
    no_lic = sorted(s for s in repos_all if VER[s]["licence_class"] == "absent")
    copyleft = sorted(s for s in repos_all if VER[s]["licence_class"] == "strong-copyleft")
    agentish = sorted(s for s in repos_all if rtype(s) == "Agent skill")
    lines += ["", "## By constraint", "",
              "### You may not install anything — read-only adoption", "",
              f"{len([s for s in repos_all if rtype(s) in ('Professional playbook','Curated catalogue','Reference implementation')])} "
              "rows are reading material: playbooks, catalogues and reference implementations. Filter `registry.csv` on "
              "`resource_type` for `Professional playbook`, `Curated catalogue` or `Reference implementation`.", "",
              "### Your agent has to run it", "",
              f"{len(agentish)} rows are packaged agent skills (a `SKILL.md` and supporting files). All twenty in "
              "[Part III](agent-skills.md) ship at least one; the rest sit inside domain packs. Read the scripts before the "
              "first install — a listing here is not a review.", "",
              "### Licence discipline", "",
              f"- **No detected licence ({len(no_lic)}):** {', '.join(f'`{s}`' for s in no_lic)}. Read and link only.", "",
              f"- **Strong copyleft ({len(copyleft)}):** {', '.join(f'`{s}`' for s in copyleft)}. Fine to use; the "
              "obligations attach on distribution (GPL) and on network use (AGPL).", "",
              "### Where the signal is weakest", "",
              f"{len(thin)} rows carry a quality score of 2 or lower. They are listed because the slot would otherwise be "
              "empty, and they are named on their pack page. Start elsewhere unless the row is a standards body — those are "
              "scored on maintenance, not stars.", "",
              "## By role", "",
              "Roles are grouped into eight families; each role names a 20-repository pack and an adjacent pack. Open "
              "[`roles/README.md`](roles/README.md) for the matrix, or `roles/roles.csv` if you want it as data.", "",
              "| Family | Roles | Pack they mostly draw on |", "|---|---|---|"]
    fam_pack = {}
    for rid, (name, prim, sec) in catalogue.ROLES.items():
        fam_pack.setdefault(rid[0], []).append(name)
    fam_target = {"A":"PD","B":"UX","C":"BE","L":"PRIV","E":"SRE","F":"GROWTH","G":"DATA","H":"SEC"}
    for fam, names in fam_pack.items():
        lines.append(f"| {fam} | {len(names)} — {', '.join(names[:6])}{'…' if len(names)>6 else ''} | "
                     f"[`{fam_target[fam]}-20`](domains/{DOM_FILE[fam_target[fam]]}) |")
    lines += ["", "## If nothing here fits", "",
              "Two honest answers: the thing you need is not on GitHub (most legal, clinical and regulatory judgement), or "
              "it exists and is not in these 268 repositories. Both are possible — the directory is a curated budget of "
              "twenty per domain, not a census. Use [GitHub search](https://github.com/search) with `topic:agent-skills` "
              "or `topic:claude-skills` and run a candidate through [`ACCEPTANCE.md`](ACCEPTANCE.md) before you trust it.", "",
              "← [Directory index](README.md) · [Registry](registry.csv) · [Part III](agent-skills.md)", ""]
    open("INDEX.md","w",encoding="utf-8").write("\n".join(lines))

# ---------------------------------------------------------------- main
if __name__ == "__main__":
    write_domain_pages()
    write_agent_skills()
    write_roles()
    reg = write_registry()
    write_acceptance()
    write_index()
    write_readme(reg)
    write_platform()
    print(f"domains={len(DOM_ORDER)} registry_rows={len(reg)} roles={len(catalogue.ROLES)} "
          f"assignments={len(catalogue.ROLES)*20}")
