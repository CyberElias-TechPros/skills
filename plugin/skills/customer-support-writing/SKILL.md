---
name: customer-support-writing
description: Use when running support or writing documentation — ticket triage and escalation, refunds and difficult conversations, help-centre and API documentation, changelogs, ADRs and avoiding AI-sounding prose. Synthesised from seven agent skills on support operations, documentation and writing quality.
license: CC-BY-4.0
version: "1.0.0"
---

# Support and technical writing — master skill

Support and documentation are the same job seen from two sides: both are the product explaining
itself. Done well, they reduce each other's volume.

## When to use this

- Setting up or repairing support operations.
- Writing help content, API docs, a changelog or an architecture decision record.
- A response needs writing that a customer will read in a bad mood.

## Ticket triage

Classify every ticket on three axes:

| Axis | Values | Use |
| --- | --- | --- |
| Severity | Blocker / degraded / question / request | Ordering and escalation |
| Cause | Product defect / confusion / data / billing / user error | Routing and prevention |
| Owner | Support / engineering / billing / trust | Accountability |

- **First response within the promise**, even if it is only "we have it, here is what happens next".
- **Reproduce before escalating**; an unreproducible ticket bounces back and costs twice.
- **Close the loop**: tell the reporter what was done. Silence is how trust is lost.
- Every ticket gets a tag; tags roll up into a weekly theme report with counts.

## Difficult conversations

- Lead with what is true, then what you will do, then when.
- Do not apologise for things you did not do; apologise for the impact you caused.
- Never blame another team, a vendor or "the system" — the customer bought one company.
- Refunds: state the policy, apply it consistently, and escalate the exceptions rather than improvise.
- Outages: acknowledge, describe impact in user terms, give next update time, and keep it.

## Help centre

- Write for the panicking user: the answer in the first two lines, steps after.
- One page per task, titled with the words users search for.
- Include the failure paths: what to do when it does not work, and what to send support.
- Screenshots decay; prefer text steps and short clips.
- Every support macro that is used twice becomes a help article.

## API and technical documentation

- Reference: every endpoint, parameter, error code, rate limit and example request/response.
- Guides: task-oriented, copy-pasteable, with a working example that runs.
- Generate reference from the specification; write guides by hand.
- Document the **failure** behaviour: what a 429 means, retry policy, idempotency.
- Version the docs with the API; mark deprecated paths clearly with dates.

## Changelogs and release notes

- Group by **user impact**: added, changed, fixed, deprecated, security.
- Written for the reader, not the commit log: "Exports now finish in seconds for large accounts",
  not "refactor exporter".
- Link to detail; keep the entry to one line.
- Deprecations get their own entry, with a date and a migration path.

## ADRs and internal documentation

- One page per irreversible decision: context, decision, options rejected, consequences, revisit
  trigger.
- Keep them next to the code, in version control, reviewed like code.
- An ADR that does not say what was rejected is a note, not a record.

## Writing that does not sound generated

- Cut the throat-clearing: "It's worth noting that", "In today's fast-paced world".
- Prefer concrete nouns and active verbs; kill nominalisations.
- Vary sentence length deliberately; uniform rhythm reads as machine output.
- No tricolons padding every paragraph, no "delve", no "seamless", no "robust solutions".
- Say the number, the name and the consequence. Specificity is what proves a human wrote it.
- Read it aloud. If you would not say it, do not ship it.

## Metrics that matter

- First response time, resolution time, reopen rate, deflection rate, satisfaction, **cost per
  ticket**.
- Theme volume over time — the only support metric that changes the product.
- Documentation: search success rate, page exit rate, "was this helpful" on the pages that matter.

## Verification

- [ ] Triage axes applied consistently; SLA measured
- [ ] Top 20 questions documented; macros written from real tickets
- [ ] Escalation path tested once end to end
- [ ] Refund policy written and applied consistently
- [ ] Changelog updated for every user-visible change
- [ ] API reference generated and current
- [ ] Weekly theme report produced and read by product
- [ ] Prose passes the read-aloud test

## What the merge took from where

- **Support operations** — Alireza Rezvani.
- **Customer support system design** — nbashaw's customer-support builder.
- **Documentation and ADR practice** — Addy Osmani.
- **Changelog automation** — wshobson/agents.
- **Code documentation** — Jeffallan.
- **Anti-AI-writing heuristics** — wshobson/agents.
- **Added here** — the triage taxonomy, the difficult-conversation rules and the support metrics set.

## Sources

| Source repository | Original skill | Stars | Licence | Vendored copy |
| --- | --- | --- | --- | --- |
| [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) | `skills/documentation-and-adrs/SKILL.md` | 123827 | MIT | `sources/addyosmani--documentation-and-adrs.md` |
| [wshobson/agents](https://github.com/wshobson/agents) | `plugins/documentation-generation/skills/changelog-automation/SKILL.md` | 43392 | MIT | `sources/wshobson--plugins-documentation-generation-changelog-automation.md` |
| [wshobson/agents](https://github.com/wshobson/agents) | `plugins/avoid-ai-writing/skills/avoid-ai-writing/SKILL.md` | 43392 | MIT | `sources/wshobson--plugins-avoid-ai-writing-avoid-ai-writing.md` |
| [alirezarezvani/claude-skills](https://github.com/alirezarezvani/claude-skills) | `business-growth/skills/support-ops/SKILL.md` | 31112 | MIT | `sources/alirezarezvani--business-growth-support-ops.md` |
| [Jeffallan/claude-skills](https://github.com/Jeffallan/claude-skills) | `plugin/skills/code-documenter/SKILL.md` | 12643 | MIT | `sources/jeffallan--plugin-code-documenter.md` |
| [Jeffallan/claude-skills](https://github.com/Jeffallan/claude-skills) | `plugin/skills/ticket-guard/SKILL.md` | 12643 | MIT | `sources/jeffallan--plugin-ticket-guard.md` |
| [nbashaw/claude-cs](https://github.com/nbashaw/claude-cs) | `.claude/skills/customer-support-builder/skill.md` | 92 | MIT | `sources/nbashaw--claude-customer-support-builder.md` |

All sources are MIT licensed; full text and copyright notices in [`/THIRD-PARTY-NOTICES.md`](../../THIRD-PARTY-NOTICES.md).

---

## Repository pack (SUPPORT-20) — verified 2026-12-10

Twenty links, chosen by hand and checked on the date above. They are pointers, not endorsements: nothing here was executed, and no licence assumption is safe until you read the repository's own file.

| # | Repository | What it is | Licence | State |
|---|---|---|---|---|
| 1 | [chatwoot](https://github.com/chatwoot/chatwoot) | Framework / library | NOASSERTION | active |
| 2 | [zammad](https://github.com/zammad/zammad) | Framework / library | AGPL-3.0 | active |
| 3 | [ux-writing-skill](https://github.com/content-designer/ux-writing-skill) | Agent skill | MIT | active |
| 4 | [vale](https://github.com/errata-ai/vale) | Testing / evaluation tool | MIT | active |
| 5 | [outline](https://github.com/outline/outline) | Framework / library | NOASSERTION | active |
| 6 | [anything-llm](https://github.com/Mintplex-Labs/anything-llm) | Framework / library | MIT | active |
| 7 | [dify](https://github.com/langgenius/dify) | Framework / library | NOASSERTION | active |
| 8 | [rasa](https://github.com/RasaHQ/rasa) | Framework / library | Apache-2.0 | active |
| 9 | [BookStack](https://github.com/BookStackApp/BookStack) | Framework / library | MIT | active |
| 10 | [documenso](https://github.com/documenso/documenso) | Framework / library | AGPL-3.0 | active |
| 11 | [languagetool](https://github.com/languagetool-org/languagetool) | Testing / evaluation tool | LGPL-2.1 | active |
| 12 | [botpress](https://github.com/botpress/botpress) | Framework / library | MIT | active |
| 13 | [typebot.io](https://github.com/baptisteArno/typebot.io) | Framework / library | NOASSERTION | active |
| 14 | [writefreely](https://github.com/writefreely/writefreely) | Framework / library | AGPL-3.0 | active |
| 15 | [freescout](https://github.com/freescout-helpdesk/freescout) | Framework / library | AGPL-3.0 | active |
| 16 | [osTicket](https://github.com/osTicket/osTicket) | Framework / library | GPL-2.0 | active |
| 17 | [textlint](https://github.com/textlint/textlint) | Testing / evaluation tool | MIT | active |
| 18 | [papercups](https://github.com/papercups-io/papercups) | Framework / library | MIT | dormant |
| 19 | [erxes](https://github.com/erxes/erxes) | Framework / library | NO LICENCE | active |
| 20 | [starter](https://github.com/mintlify/starter) | Framework / library | MIT | active |

Roles that draw on this pack: `A7` `A8` `B5` `L2` `E2` `E3` `F3` `F4`.

Ask the whole directory with `skillrouter ask "…"`, or call the `search_repositories` MCP tool.
