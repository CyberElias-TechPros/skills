# Part III — twenty dedicated AI-agent skill repositories

*Verified 2026-12-10 · 20 repositories · links only, nothing vendored*

An **agent skill** here means a repository whose primary artefact is a packaged instruction set for a coding or knowledge agent — typically a `SKILL.md` (Claude Skills, Codex skills, Cursor rules, Copilot prompts) with supporting references and scripts. That is a different object from a library or a curated link list, which is why it gets its own part rather than sitting inside a domain pack.

| # | Repository | Stars | Licence | Last push | What it packages |
|---|---|---:|---|---|---|
| 1 | [anthropics/skills](https://github.com/anthropics/skills) | 206,468 | none | 2026-12-04 | Public repository for Agent Skills |
| 2 | [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills) | 35,752 | none | 2026-11-20 | Vercel's official collection of agent skills |
| 3 | [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) | 123,840 | MIT | 2026-12-03 | Production-grade engineering skills for AI coding agents. |
| 4 | [alirezarezvani/claude-skills](https://github.com/alirezarezvani/claude-skills) | 31,113 | MIT | 2026-12-05 | 410 Claude Code skills & agent skills & plugins (120+ Agents, custom commands, 410+ … |
| 5 | [wshobson/agents](https://github.com/wshobson/agents) | 43,394 | MIT | 2026-12-08 | Plugins, agents, skills, and commands for Claude Code, Codex CLI, Cursor, OpenCode, … |
| 6 | [Jeffallan/claude-skills](https://github.com/Jeffallan/claude-skills) | 12,645 | MIT | 2026-12-09 | 72 Specialized Skills for Full-Stack Developers. Transform Claude Code into your expert … |
| 7 | [proffesor-for-testing/agentic-qe](https://github.com/proffesor-for-testing/agentic-qe) | 544 | MIT | 2026-12-08 | Agentic QE Fleet is an open-source AI-powered QA/QE platform designed for use with … |
| 8 | [obra/superpowers](https://github.com/obra/superpowers) | 335,611 | MIT | 2026-12-10 | An agentic skills framework & software development methodology that works. |
| 9 | [github/awesome-copilot](https://github.com/github/awesome-copilot) | 41,986 | MIT | 2026-12-10 | Community-contributed instructions, agents, skills, and configurations to help you make … |
| 10 | [southleft/figma-console-mcp-skills](https://github.com/southleft/figma-console-mcp-skills) | 102 | MIT | 2026-08-16 | The most powerful Figma Console MCP capabilities, repackaged as Markdown skills for the … |
| 11 | [K-Dense-AI/scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills) | 60,114 | MIT | 2026-12-07 | Turn any AI agent into an AI Scientist. The #1 Agent Skills library for science, used by … |
| 12 | [Orchestra-Research/AI-Research-SKILLs](https://github.com/Orchestra-Research/AI-Research-SKILLs) | 15,139 | MIT | 2026-10-11 | Comprehensive open-source library of AI research and engineering skills for any AI … |
| 13 | [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) | 65,489 | MIT | 2026-12-09 | Marketing skills for Claude Code and AI agents. CRO, copywriting, SEO, analytics, and … |
| 14 | [deanpeters/Product-Manager-Skills](https://github.com/deanpeters/Product-Manager-Skills) | 8,318 | NOASSERTION | 2026-12-07 | Product Management skills framework built on battle-tested methods for Claude Code, … |
| 15 | [RefoundAI/lenny-skills](https://github.com/RefoundAI/lenny-skills) | 1,620 | MIT | 2026-07-16 | 86 product management skills from Lenny's Podcast for Claude Code and AI agents. Hiring, … |
| 16 | [plugin87/ux-ui-agent-skills](https://github.com/plugin87/ux-ui-agent-skills) | 3,301 | MIT | 2026-11-18 | Design-system skills for Claude Code, Codex, Cursor, Copilot and Gemini CLI: DTCG … |
| 17 | [Community-Access/accessibility-agents](https://github.com/Community-Access/accessibility-agents) | 472 | MIT | 2026-12-09 | WCAG 2.2 AA accessibility review for AI coding tools: Agent Skills, an edit gate and … |
| 18 | [petrkindlmann/qa-skills](https://github.com/petrkindlmann/qa-skills) | 341 | MIT | 2026-11-16 | 50 QA and test-automation skills for Claude Code, Codex, Cursor, and any Agent Skills … |
| 19 | [LukasNiessen/kubernetes-skill](https://github.com/LukasNiessen/kubernetes-skill) | 514 | MIT | 2026-09-13 | Kubernetes Skill for Claude Code and Codex. LLMs hallucinate a lot with K8s - KubeShark … |
| 20 | [evolsb/claude-legal-skill](https://github.com/evolsb/claude-legal-skill) | 530 | MIT | 2026-07-23 | AI-powered contract review skill with CUAD risk detection, market benchmarks, and … |

## How to judge one before you install it

Agent skills execute instructions on your machine with your credentials. The claims in a skill's README are not evidence. Check, in this order:

1. **Licence** — absent means you may read it and link to it, not copy it. 2 of the twenty here have no detected licence; that is not a formality.
2. **Blast radius** — does the skill run shell commands, hit the network, or write files? Read every script it ships with before the first `install`.
3. **Scope** — a skill that says "do my whole job" is usually a prompt with a personality. Look for narrow triggers and explicit stop conditions.
4. **Currency** — a skill written against a model generation older than the one you run may still be useful, but the failure mode is silent (it works, and is subtly wrong).
5. **Provenance** — who wrote it, and are they answerable? An anonymous account with a 40k-star repo and no commits beyond the initial dump is a supply-chain risk, not a shortcut.

## What this repository itself already contains

The `skills/` directory at the root of this repo holds 103 skill files copied verbatim from 15 sources, with provenance headers and a per-repo copyright table in `THIRD-PARTY-NOTICES.md`. Those are the ones that were safe to copy. The twenty above are broader than that set — several are cited only, because their licence forbids redistribution.

← [Directory index](README.md) · [Domain packs](domains/) · [Roles](roles/README.md)
