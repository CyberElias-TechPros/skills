# GitHub Skills and Professional Capability Directory

*Built 2026-12-10 · 13 skill domains × 20 repositories · 53 professional roles × 20-repository packs · 20 dedicated agent-skill repositories · 280 slots · 267 unique repositories · links and metadata only*

This is a **curated discovery catalogue**. It answers one question — *given this capability or this role, which twenty public repositories should I read, install or test first?* — and it answers it with a date, a licence and a maintenance status attached to every row, so the answer can be checked.

It is **not** an installation manifest. Nothing here is audited for security, nothing here is vendored, and a listing is not an endorsement. Every entry was verified to exist and to be what it claims to be; none was verified to be safe.

## Two classification systems, one corpus

| System | Count | Answer it gives | File |
|---|---:|---|---|
| Capability domains | 13 × 20 | "I need to do X — where do I start?" | [`domains/`](domains/) |
| Professional roles | 53 × 20 | "I am this role — what is my canon?" | [`roles/`](roles/README.md) |
| Agent-skill repositories | 20 | "Which instruction packs can my agent run?" | [`agent-skills.md`](agent-skills.md) |

The role system does not multiply the corpus. A role's twenty *is* its primary domain pack; 53 roles and 13 packs produce **1,060 assignments over 267 unique repositories**. That reuse is stated here because a "1,000 repositories" headline would be false.

## The thirteen packs

| # | Pack | Domain | Unique repos | Notable absence |
|---|---|---|---:|---|
| 01 | [`PD-20`](domains/01-product-discovery.md) | Product discovery | 20 | Now leads with two real agent skills (user research, PM method) and qualitative-coding tools; the analytics tail is still product telemetry rather than discovery craft. |
| 02 | [`AI-20`](domains/02-ai-ml-engineering.md) | AI/ML engineering | 20 | Saturated with frameworks, thin on evaluation practice that survives contact with production. |
| 03 | [`UX-20`](domains/03-ux-ui-design.md) | UX/UI design | 20 | Component libraries, one design-system agent skill, and a token pipeline. Design *judgement* is still yours to supply. |
| 04 | [`SEC-20`](domains/04-security.md) | Security | 20 | Tools dominate. The standards (ASVS, Cheat Sheets) are the part you actually read. |
| 05 | [`A11Y-20`](domains/05-accessibility.md) | Accessibility | 20 | Small field, real tools, and an agent skill for reviews. Vendor overlays are deliberately excluded — none are listed. |
| 06 | [`PRIV-20`](domains/06-privacy-legal-and-compliance.md) | Privacy, legal and compliance | 20 | The weakest domain on GitHub: policy repos outnumber working implementations. Nothing here substitutes for a lawyer. |
| 07 | [`FE-20`](domains/07-frontend-engineering.md) | Frontend engineering | 20 | Deep and healthy. The hard part is choosing one, not finding twenty. |
| 08 | [`QA-20`](domains/08-testing-and-qa.md) | Testing and QA | 20 | Strong tooling, weak on test *strategy*; the strategy lives in your head and your gates. |
| 09 | [`BE-20`](domains/09-backend-and-apis.md) | Backend and APIs | 20 | Abundant. The risk is framework lock-in, not scarcity. |
| 10 | [`SRE-20`](domains/10-devops-and-sre.md) | DevOps and SRE | 20 | Well covered: infra-as-code, observability, and incident practice all have canonical repos. |
| 11 | [`DATA-20`](domains/11-data-and-analytics.md) | Data and analytics | 20 | Strong on tooling, thinner on governance tooling a small team can actually run. |
| 12 | [`GROWTH-20`](domains/12-marketing-and-growth.md) | Marketing and growth | 20 | Three marketing agent skills and real attribution tooling; still no credible open experimentation *practice* beyond GrowthBook. |
| 13 | [`SUPPORT-20`](domains/13-customer-support-and-writing.md) | Customer support and writing | 20 | Helpdesk software plus one UX-writing skill. The support craft is in the writing, which is in `skills/`. |

Every pack holds twenty slots. Where a pack lists one repository twice — or where the same repository appears in two packs — the count above shows the unique figure and the pack page names it. Reuse across packs is deliberate; duplication inside a pack is not, and none remains.

## What was actually verified

| Fact | Result on 2026-12-10 |
|---|---|
| Slots checked against the GitHub API | 280 |
| Slots that resolved to a real repository | 280 |
| Unique repositories | 267 |
| Permissive licence | 187 |
| Docs-CC | 4 |
| Weak copyleft | 9 |
| Strong copyleft | 21 |
| Source-available | 0 |
| **No licence detected** | **9** |
| Licence unclear (GitHub could not classify) | 37 |
| Active (pushed within two years) | 255 |
| Dormant | 4 |
| Archived | 8 |
| Rows that are packaged agent skills | 31 |

**Security is assessed at two levels, not one.** Every repository gets four hygiene facts from the API — `SECURITY.md`, dependabot, GitHub Actions workflows, lockfile — and 27 agent-skill repositories were cloned and statically scanned (7.1M lines, 18 rules, `ruff --select S`, `eslint-plugin-security` over 5,387 JS/TS files, and `npm audit` over 1,295 production dependencies). What came out: one substantive finding, 128 documentation-level leads, and 751 hits that were the security tooling doing its job. See [`audit/FINDINGS.md`](audit/FINDINGS.md). No repository was executed; dependency advisories were checked for the six projects that ship a lockfile, not for Python.

Stars, licences, last-push dates and archived flags are **API reads on 2026-12-10**, not estimates. They will drift. `verify.py` re-runs the whole check and rewrites `verification.csv`; if you are reading this more than a quarter after that date, re-run it before you rely on a number.

## What is in this directory

| File | What it is |
|---|---|
| [`README.md`](README.md) | This index, the method, and the qualification |
| [`INDEX.md`](INDEX.md) | The router: 38 questions → the two to four repositories that answer each |
| [`ACCEPTANCE.md`](ACCEPTANCE.md) | The five gates, the six-type taxonomy, and what is *not* checked |
| [`domains/`](domains/) | Thirteen packs, twenty rows each, one row per repository |
| [`roles/README.md`](roles/README.md) | The 53 roles, their packs, and the 50-vs-53 reconciliation |
| [`roles/roles.csv`](roles/roles.csv) | Role → pack mapping, machine-readable |
| [`roles/assignment-matrix.csv`](roles/assignment-matrix.csv) | All 1,060 role-to-repository assignments |
| [`agent-skills.md`](agent-skills.md) | Part III: twenty dedicated agent-skill repositories |
| [`registry.csv`](registry.csv) | The fourteen-field schema from the brief, plus a `skill_files` evidence column |
| [`verification.csv`](verification.csv) | The raw API facts behind every row, with the date |
| [`skillscan.json`](skillscan.json) | `SKILL.md` file counts per agent-skill repository, read from the git tree |
| [`audit/`](audit/README.md) | Hygiene for all 267 repositories; a static scan, `ruff` and `eslint` over 27 agent-skill repositories; the findings |
| [`tests/`](tests/test_integrity.py) | 17 offline tests: pack sizes, verification, schema, links, audit coverage. Runs in CI |
| [`PLATFORM.md`](PLATFORM.md) | What it would take to turn this into a live intelligence platform |
| [`catalogue.py`](catalogue.py) · [`verify.py`](verify.py) · [`build.py`](build.py) | The directory is generated, not typed — reproduce it with these |

## Method

1. **Author the slot list, then distrust it.** The first draft had 280 slots and 10 of them were wrong — four were organisation pages, six were dead or renamed. Every slot was re-checked; the failures were replaced, not deleted, and the replacements are the ones now listed.
2. **Verify against the API, not against memory.** `gh api repos/<owner>/<repo>` for all 280: existence, stars, SPDX licence, last push, archived flag. Output written to `verification.csv` with the date on every row.
3. **Classify the resource, not just the topic.** Each repository gets one of six types. This is what keeps the packs honest: a pack of twenty link lists is not a pack of twenty tools.
4. **Score what the metadata can support.** A 1–5 adoption and maintenance signal from stars, last push and licence clarity. It is not a review and it is not presented as one.
5. **Name the gaps in the pack itself.** Every domain page ends with the duplicates in it, the thin entries, the unlicensed entries and the copyleft entries. Nothing is padded silently to reach twenty.

## The qualification

> This directory is a curated discovery catalogue, not a fully audited installation manifest.
>
> Repositories are linked and described in their own words; no code is copied into this repository by this
> directory (the `skills/` tree is a separate, earlier artefact with its own provenance record). Licensing is
> reported as GitHub reports it — a licence class is not legal advice, and GitHub's detection is not
> infallible. Maintenance status is a date, not a promise. Security, code quality and the accuracy of each
> repository's own claims were **not** assessed. Attribution is complete: every entry links to its origin,
> and the repositories that forbid redistribution are cited only.

## How to use it

- **If you own a capability** ("we need accessibility"), open the pack. Rows 1–5 are hand-picked entry points; after that the order is by the automated signal. The honest notes tell you where the pack is weak.
- **If you own a role**, open [`roles/README.md`](roles/README.md), read your twenty, then read the adjacent pack at the boundary you actually own.
- **If you are building tooling**, take [`registry.csv`](registry.csv) and [`PLATFORM.md`](PLATFORM.md). The schema is designed to be the seed of a live system, not a spreadsheet.
- **If you want to query it instead of reading it**, use [`skillrouter`](../router/README.md): `./bin/skillrouter ask "…"` on the command line, or `python3 -m router.mcp_server` as an MCP server for a coding agent. Same data, dated the same day.

## What this directory is not

- Not a security review. Nothing here is endorsed as safe to run.
- Not exhaustive. Twenty is a budget, not a claim of completeness; every pack names what it is missing.
- Not a legal opinion. The privacy and compliance rows are tools and texts, not advice. The Nigerian Data Protection Act 2023 and the GDPR are both named where relevant, and neither is satisfied by installing a repository.
- Not a substitute for the role files. The twenty tell you what to read; `app-planning/roles/` tells you what the role is accountable for.

← [Repository root](../README.md) · [Phase-3 skill corpus](../skills/README.md)
