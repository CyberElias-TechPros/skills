---
name: agent-skill-authoring
description: Turn a discipline into a skill an agent can execute: a trigger, a procedure, the gates, the anti-patterns and the provenance — then harmonise many sources… Use when working on AGENT-20 concerns in the Skills Directory repository; 12 verified sources, this app's gates and its anti-patterns.
license: CC-BY-4.0
version: "1.0.0"
metadata:
  pack: AGENT-20
  areas: T11, D12
  domain-master: skills/product-discovery/SKILL.md
---

# Authoring and harmonising agent skills

Turn a discipline into a skill an agent can execute: a trigger, a procedure, the gates, the anti-patterns and the provenance — then harmonise many sources without copying their licences into a problem.

## When to use this

- Adding or regenerating a skill under `skills/` or `skills/atlas/`.
- Merging several public skills into one.
- A skill reads well but an agent cannot follow it.

## What this app already does

- Every master skill is frontmatter + when to use + procedure + practices + anti-patterns + verification, and its sources are vendored beside it with a provenance header.
- `tools/build_atlas.py` generates the app-specific atlas; `tools/build_plugin.py` packages the masters for installation; both are checked in CI with `--check`.
- Only MIT-licensed content is vendored; everything else is cited with a link and a licence note.

## Procedure

1. Write the trigger first: when should an agent load this instead of improvising?
2. Make the procedure executable: verbs, file paths, commands, and a check per step.
3. Add the gates that prove the work, and the anti-patterns that waste a reviewer's time.
4. Harmonise by deduplicating procedures, not by concatenating prose; keep the best checklist from each source.
5. Record provenance: repo, path, commit, licence, and what was taken.
6. Tailor last: replace generic advice with this repository's files, commands and invariants.

## Gates — none of these may fail

```console
python3 tools/build_atlas.py --check
python3 tools/build_plugin.py --check
```

## Anti-patterns in this app

- A skill that restates a topic without a procedure.
- Vendoring unlicensed content 'for reference'.
- A skill that contradicts the repository's own test commands.

## Sources — 12 verified repositories

| Repository | Licence | State | Verified | What it is |
|---|---|---|---|---|
| [`Community-Access/accessibility-agents`](https://github.com/Community-Access/accessibility-agents) | MIT (permissive) | active | 2026-12-10 | WCAG 2.2 AA accessibility review for AI coding tools: Agent Skills, an edit gate and accessibility scanners… |
| [`evolsb/claude-legal-skill`](https://github.com/evolsb/claude-legal-skill) | MIT (permissive) | active | 2026-12-10 | AI-powered contract review skill with CUAD risk detection, market benchmarks, and lawyer-ready redlines.… |
| [`coreyhaines31/marketingskills`](https://github.com/coreyhaines31/marketingskills) | MIT (permissive) | active | 2026-12-10 | Marketing skills for Claude Code and AI agents. CRO, copywriting, SEO, analytics, and growth engineering. |
| [`wshobson/agents`](https://github.com/wshobson/agents) | MIT (permissive) | active | 2026-12-10 | Plugins, agents, skills, and commands for Claude Code, Codex CLI, Cursor, OpenCode, Antigravity CLI, GitHub… |
| [`Orchestra-Research/AI-Research-SKILLs`](https://github.com/Orchestra-Research/AI-Research-SKILLs) | MIT (permissive) | active | 2026-12-10 | Comprehensive open-source library of AI research and engineering skills for any AI model. Package the skills… |
| [`alirezarezvani/claude-skills`](https://github.com/alirezarezvani/claude-skills) | MIT (permissive) | active | 2026-12-10 | 410 Claude Code skills & agent skills & plugins (120+ Agents, custom commands, 410+ skills, customizable… |
| [`Jeffallan/claude-skills`](https://github.com/Jeffallan/claude-skills) | MIT (permissive) | active | 2026-12-10 | 72 Specialized Skills for Full-Stack Developers. Transform Claude Code into your expert pair programmer. |
| [`plugin87/ux-ui-agent-skills`](https://github.com/plugin87/ux-ui-agent-skills) | MIT (permissive) | active | 2026-12-10 | Design-system skills for Claude Code, Codex, Cursor, Copilot and Gemini CLI: DTCG tokens, WCAG 2.2 AA to AAA,… |
| [`proffesor-for-testing/agentic-qe`](https://github.com/proffesor-for-testing/agentic-qe) | MIT (permissive) | active | 2026-12-10 | Agentic QE Fleet is an open-source AI-powered QA/QE platform designed for use with Coding Agents (works best… |
| [`RefoundAI/lenny-skills`](https://github.com/RefoundAI/lenny-skills) | MIT (permissive) | active | 2026-12-10 | 86 product management skills from Lenny's Podcast for Claude Code and AI agents. Hiring, user research,… |
| [`deanpeters/Product-Manager-Skills`](https://github.com/deanpeters/Product-Manager-Skills) | NOASSERTION (unclear) | active | 2026-12-10 | Product Management skills framework built on battle-tested methods for Claude Code, Cowork, Codex, and AI… |
| [`petrkindlmann/qa-skills`](https://github.com/petrkindlmann/qa-skills) | MIT (permissive) | active | 2026-12-10 | 50 QA and test-automation skills for Claude Code, Codex, Cursor, and any Agent Skills Standard runtime. |

These are catalogue rows verified on 2026-12-10; the licence shown is what GitHub reports. Read a licence before copying code, and prefer the repository's own documentation over any summary. The generic method for this discipline is [`skills/product-discovery/SKILL.md`](../../product-discovery/SKILL.md); this file is the app-specific procedure derived from it and from these sources.

---

Generated by `tools/build_atlas.py` from `tools/atlas_source.py` and `app/data/catalogue.json`. Do not edit by hand.
