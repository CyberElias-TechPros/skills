# Curated AI skills

Thirteen domain skills, each a **master synthesis** of the best public agent skills in that domain,
with every source vendored verbatim beside it.

| Skill | Sources | What it covers |
| --- | --- | --- |
| [`product-discovery`](product-discovery/SKILL.md) | 10 | Problem framing, interviews, ICP, validation, prioritisation, spec handoff |
| [`ux-ui-design`](ux-ui-design/SKILL.md) | 8 | Flows, states, tokens, components, visual foundations, design QA |
| [`accessibility`](accessibility/SKILL.md) | 10 | WCAG 2.2 AA, ARIA, contrast, forms, cognitive access, testing matrix |
| [`frontend-engineering`](frontend-engineering/SKILL.md) | 8 | Rendering decisions, performance budgets, component practice, debugging |
| [`backend-and-apis`](backend-and-apis/SKILL.md) | 8 | API contracts, schema, migrations, concurrency, SQL performance |
| [`data-and-analytics`](data-and-analytics/SKILL.md) | 8 | Event taxonomy, metric definitions, dashboards, experiments, attribution |
| [`ai-ml-engineering`](ai-ml-engineering/SKILL.md) | 8 | RAG, embeddings, prompts, evals, cost control, AI security |
| [`security`](security/SKILL.md) | 8 | Threat modelling, attack trees, secure review, pen testing, hardening |
| [`privacy-legal-compliance`](privacy-legal-compliance/SKILL.md) | 5 | Data maps, lawful bases, DSARs, DPIAs, contracts, retention |
| [`testing-qa`](testing-qa/SKILL.md) | 7 | Risk-based strategy, E2E, Playwright/Cypress, exploratory charters |
| [`devops-sre`](devops-sre/SKILL.md) | 8 | CI/CD, Kubernetes, deployment strategy, observability, drills |
| [`marketing-growth`](marketing-growth/SKILL.md) | 8 | CRO, SEO, copy, ads, pricing, churn, channel selection |
| [`customer-support-writing`](customer-support-writing/SKILL.md) | 7 | Triage, difficult conversations, docs, changelogs, AI-free prose |

Total: **103 vendored skills** from **15 repositories**, 1,546 skills indexed during curation.

## How these were curated

1. **Search** — GitHub repository search across `topic:claude-skills`, `topic:agent-skills`, and 16
   domain keyword queries; ranked by stars and filtered for licence.
2. **Index** — shallow-cloned 16 repositories and indexed every `SKILL.md` (1,546 files), with
   frontmatter name and description.
3. **Score** — each skill scored against domain keyword sets, weighted by path relevance.
4. **Deduplicate** — maximum of two skills per repository per domain by default, so no single source
   dominates; specialist collections were allowed more where they were the only credible source.
5. **Licence check** — only MIT-licensed content copied. Unlicensed or ambiguous repositories are
   cited, never copied.
6. **Vendor** — verbatim copy with a provenance header (source, path, commit, stars, licence).
7. **Synthesise** — each master file merges the practices, adds the missing judgement calls, and
   records exactly what came from where.

## Honest findings about the ecosystem

- **"Top 20 per skill" does not exist.** For most domains there are 5–10 credible sources, not 20.
  The ecosystem is dominated by a handful of large generalist collections; domain depth is thin
  almost everywhere except accessibility, security, marketing and Kubernetes.
- **Six repositories supply two thirds of the material**: wshobson/agents, alirezarezvani/claude-skills,
  Jeffallan/claude-skills, coreyhaines31/marketingskills, Community-Access/accessibility-agents and
  RefoundAI/lenny-skills.
- **Most "skills" are prompt plays, not procedure.** The best ones (the ones merged here) encode a
  workflow, a checklist and failure modes; the weakest restate a topic.
- **Privacy, legal, data engineering and support are genuinely underserved** — 5–7 sources each, and
  much of that is document templates rather than method.
- **Licensing is a mess.** A large share of popular skill repositories carry no licence at all, which
  means they cannot legally be vendored. Those are cited only.

## The app-specific atlas

The masters above are general. [`atlas/`](atlas/README.md) holds **23 skills written for this
repository**: each one takes a discipline, states what it means here (files, commands, invariants),
gives a procedure, the gates that must pass and the anti-patterns that waste a review, and cites at
least ten verified source repositories from the catalogue. Generated from
`tools/atlas_source.py` by `python3 tools/build_atlas.py`; checked in CI with `--check`.

## Using a master skill

Each `SKILL.md` is self-contained: purpose, when to use it, workflow, practices, anti-patterns and a
verification list. The `sources/` directory beside it holds the originals if you want depth on a
specific technique.

Agent-skill frontmatter is present, so these load directly in Claude Code, Codex, Cursor and other
harnesses that read `SKILL.md`.

## Where these sit — the capability directory

The corpus below is the *copied* material: 103 skill files that were safe to vendor. The curated discovery catalogue next to it — [`directory/`](../directory/README.md) — maps 13 capability domains and 53 professional roles onto 267 verified public repositories, links only, with stars, licences and last-push dates read from the GitHub API on 2026-12-10. Start there if you want to know what exists; come back here for the text of the skills themselves.
