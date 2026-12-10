# skills

Reusable playbooks for planning and building software.

## `app-planning` — the App Planning Master System

A six-layer, 72-area planning system for any app, in any industry, at any scale.

| File | What it is |
| --- | --- |
| [`SKILL.md`](app-planning/SKILL.md) | Entry point: how to run the system end to end, layer map, operating principles |
| [`MASTER.md`](app-planning/MASTER.md) | The master framework — 72 areas × nine fields (purpose, requirement, options, dependencies, risks, owner, evidence, acceptance, lifecycle) |
| [`PROFILING.md`](app-planning/PROFILING.md) | The profiling system — 20 dimensions, three independent scales (complexity, assurance, purpose depth), weights per tier, profile card, worked examples, hybrid rule |
| [`ARCHETYPES.md`](app-planning/ARCHETYPES.md) + [`profiles/atlas.csv`](app-planning/profiles/atlas.csv) | 85 software archetypes in six families — tiers, deep areas, classic failure mode per type, eight deep dives, and an atlas of 57 further forms |
| [`ASSESSMENT.md`](app-planning/ASSESSMENT.md) | Discovery instrument — 28 profile questions, trigger rules for conditional areas, a 16-source engine for finding unknown requirements, tailoring by team/model/industry/stage |
| [`GATES.md`](app-planning/GATES.md) | G0–G7 stage gates with required evidence, reviewer questions, failure conditions, waivers |
| [`REGISTERS.md`](app-planning/REGISTERS.md) | Ten registers, a shared ID scheme, and the assumption → decision → requirement → evidence chain |
| [`CHECKLISTS.md`](app-planning/CHECKLISTS.md) | Eight specialist verification passes: product, engineering, data, security, legal, finance, delivery, operations |
| [`templates/`](app-planning/templates/) | Brief, PR/FAQ, specification, architecture description, ADR, threat model, test plan, launch checklist, runbook, retirement plan |
| [`registers/`](app-planning/registers/) | Blank CSV registers, usable in a spreadsheet, database or issue tracker |
| [`roles/`](app-planning/roles/README.md) | 53 roles in eight families — skills, four-level depth ladders, decision rights, failure modes, hiring signals; generated 72-area ownership matrix; necessity by stage; symptom → missing role diagnostic |
| [`STANDARDS.md`](app-planning/STANDARDS.md) | Which real standards govern each domain, which bind a small team, and what no standard covers |
| [`INSTRUMENTS.md`](app-planning/INSTRUMENTS.md) | Everything beyond the checklist: documents, methods, models, forums, contracts, framework scorecard |

## `skills/` — curated AI skills

Thirteen domain skills, each a master synthesis of the best public agent skills, with **103 source
skills vendored verbatim** from 15 MIT-licensed repositories beside them.

| Domain | Sources |
| --- | --- |
| product-discovery · ux-ui-design · accessibility | 10 · 8 · 10 |
| frontend-engineering · backend-and-apis · data-and-analytics | 8 · 8 · 8 |
| ai-ml-engineering · security · privacy-legal-compliance | 8 · 8 · 5 |
| testing-qa · devops-sre · marketing-growth · customer-support-writing | 7 · 8 · 8 · 7 |

Start at **[`skills/README.md`](skills/README.md)** for the index and curation method, or go straight
to a domain's `SKILL.md`. Provenance for every copied file is in
[`sources/registry.csv`](sources/registry.csv); licensing in
[`THIRD-PARTY-NOTICES.md`](THIRD-PARTY-NOTICES.md).

## `directory/` — GitHub skills and professional capability directory

Thirteen capability packs of twenty repositories each, fifty-three professional roles mapped onto those
packs, and twenty dedicated agent-skill repositories — **280 slots, 267 unique repositories, every row
verified against the GitHub API on 2026-12-10** with stars, licence, last push and archived status.

It is a discovery catalogue, not an installation manifest: links and metadata only, nothing vendored,
no security review claimed, and every pack names its own gaps rather than padding to twenty.

| File | What it holds |
| --- | --- |
| [`directory/README.md`](directory/README.md) | Index, method, verification results, the qualification |
| [`directory/INDEX.md`](directory/INDEX.md) | Router: 35 questions → the two to four repositories that answer each |
| [`directory/audit/FINDINGS.md`](directory/audit/FINDINGS.md) | Security and code-quality pass: hygiene for all 267 repositories, static scan of 27 agent-skill repositories |
| [`directory/domains/`](directory/domains/) | 13 packs × 20 repositories, typed and dated |
| [`directory/roles/`](directory/roles/README.md) | 53 roles → packs, plus 1,060 role-to-repository assignments as CSV |
| [`directory/agent-skills.md`](directory/agent-skills.md) | Part III: twenty agent-skill repositories and how to vet one |
| [`directory/registry.csv`](directory/registry.csv) | 14-field metadata schema, one row per repository |
| [`directory/PLATFORM.md`](directory/PLATFORM.md) | The intelligence-platform recommendation, designed |

Regenerate the whole tree with `cd directory && python3 verify.py && python3 build.py` (needs `gh` auth).
Seventeen offline integrity tests guard the output and run in CI ([`.github/workflows/validate.yml`](.github/workflows/validate.yml));
[`SECURITY.md`](SECURITY.md) states what is in scope in this repository and what is not.
