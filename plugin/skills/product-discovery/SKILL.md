---
name: product-discovery
description: Use when deciding what to build and whether it is worth building — problem framing, customer interviews, ICP definition, idea validation, competitor analysis, opportunity sizing and roadmap prioritisation. Synthesised from ten agent skills on continuous discovery, customer research and spec-driven development.
license: CC-BY-4.0
version: "1.0.0"
---

# Product discovery — master skill

Discovery is not a phase that ends when build starts. It is the loop that keeps a team from
building something nobody needs, and it is measured by **decisions changed**, not interviews run.

## When to use this

- Before writing a specification, and again whenever a new segment, market or major feature appears.
- When the roadmap is being set by the loudest customer or the highest-paid opinion.
- When a build is slipping and nobody can say which requirement is load-bearing.

## The loop

1. **Frame the decision.** Write the question you are trying to answer and the decision it changes
   ("Should we support teams at launch?"). No decision attached means no research.
2. **Choose the cheapest evidence that could change your mind.** Behaviour over opinion, always.
3. **Collect it in the field, not the meeting room.** Talk to people who did the thing recently.
4. **Synthesise into themes with counts.** Three of nine mentioned it; that is a finding. One person
   said it loudly; that is an anecdote.
5. **Decide, record, and set a kill criterion.** Update the assumption register; if the evidence
   contradicts the plan, the plan loses.
6. **Re-enter at the next uncertainty**, not at the next calendar quarter.

## Customer interviews that produce evidence

- **Ask about the past, not the future.** "Walk me through the last time this happened" beats "would
  you use…" every time. Hypotheticals produce politeness.
- **Follow the money and the workaround.** What did they pay for, build, or work around? A
  spreadsheet maintained for two years is stronger evidence than an enthusiastic maybe.
- **Silence is a tool.** Ask, then stop talking. The second sentence is usually the honest one.
- **Never pitch mid-interview.** Once you describe the idea, the rest of the interview is about your
  idea, not their problem.
- **Recruit for recency and role**, not for enthusiasm: people who did the job in the last month and
  own the consequence.
- **Count themes, not quotes.** Maintain a table: theme, frequency, segment, verbatim, confidence.

## Defining the customer

- **ICP as constraints, not adjectives.** Firmographics or demographics that are checkable, plus the
  trigger event that makes them act now.
- **Excluded segments written down.** "Not for enterprise procurement-heavy buyers" prevents a year
  of drift.
- **Buyer ≠ user ≠ beneficiary.** Name all three; a product that delights the user and terrifies the
  buyer does not sell.
- **Willingness to pay is a behaviour**: a deposit, a signed pilot, a pre-order, a priced waitlist.

## Validation tests, cheapest first

| Test | Cost | Answers | Fails when |
| --- | --- | --- | --- |
| Five problem interviews | Days | Is the problem real and frequent? | You ask leading questions |
| Workaround teardown | Days | What does the status quo cost? | You accept "it's fine" |
| Fake door / landing test | Days | Will anyone click with intent? | Traffic is unrepresentative |
| Concierge / manual delivery | Weeks | Is the outcome valuable enough to pay for? | You never ask for money |
| Paid pilot / LOI | Weeks | Will budget move? | Procurement theatre |
| Prototype test | Weeks | Can people complete the core task? | You test your favourite flow |

## Competitors and substitutes

- Map **three to five** real competitors plus the true substitutes: spreadsheet, WhatsApp group,
  intern, nothing.
- Compare on the axis your buyer cares about (time to value, price, integration, trust), not on the
  feature grid everyone publishes.
- Read their **one-star reviews** and their changelogs: what they removed and why tells you more than
  what they added.
- State the moat as a **mechanism** (switching cost, network, scale, counter-positioning, cornered
  resource, process power) — not as a head start.

## Prioritisation that survives scrutiny

- Pick one model and keep it for at least two quarters: RICE, ICE, cost-of-delay, or opportunity
  scoring. Publish the inputs so the argument is about the inputs, not the ranking.
- **Every item carries its job story and its evidence source.** No evidence → speculative bucket,
  capped at a share of capacity.
- **Say what you are not doing**, in writing, with the reason. The won't-list is the strategy.
- Re-score when the assumption register changes, not when the quarter ends.

## Specification handoff

- Write the **PR/FAQ first**: the announcement and its FAQs. If the announcement is not interesting
  or not honest, stop.
- Convert to requirements with acceptance criteria and state models. Every lifecycle (subscription,
  booking, invitation, refund) gets a state diagram.
- Include the invisible 30%: signup, billing, admin, legal, export, deletion, notifications, error
  pages. They are always underestimated.
- Trace each requirement to a test and to the job story it serves.

## Anti-patterns

- Discovery theatre: interviews that confirm the roadmap.
- Personas built from demographics rather than behaviour.
- "Users asked for X" without asking how many, how often, and what they did instead.
- TAM borrowed from an analyst deck you cannot decompose.
- Validating with the same six friendly users forever.
- Killing discovery when build starts — that is when the assumptions get expensive.

## Verification

- [ ] Every open decision has a written question and the decision it changes
- [ ] Interviews recorded as themes with counts and segments
- [ ] Willingness-to-pay evidence exists, not just enthusiasm
- [ ] Excluded segments and non-goals written down
- [ ] Each roadmap item has a job story, an evidence source and a confidence level
- [ ] Top assumptions have tests, owners, dates and kill criteria
- [ ] The PR/FAQ exists and has been read by everyone building

## What the merge took from where

- **Continuous discovery cadence, interview technique, ICP definition, idea validation, roadmap
  prioritisation** — RefoundAI's product skills (the strongest, most decision-oriented source).
- **Customer research and competitor profiling** — Corey Haines' marketing skills.
- **Spec-driven development and idea refinement** — Addy Osmani's agent skills.
- **Interview mapping** — Alireza Rezvani's research-ops skill.
- **Added here** — evidence hierarchy, won't-list discipline, validation cost table, and the
  requirement-to-test traceability that none of the sources included.

## Sources

| Source repository | Original skill | Stars | Licence | Vendored copy |
| --- | --- | --- | --- | --- |
| [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) | `skills/spec-driven-development/SKILL.md` | 123827 | MIT | `sources/addyosmani--spec-driven-development.md` |
| [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) | `skills/idea-refine/SKILL.md` | 123827 | MIT | `sources/addyosmani--idea-refine.md` |
| [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) | `skills/customer-research/SKILL.md` | 65473 | MIT | `sources/coreyhaines31--customer-research.md` |
| [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) | `skills/competitor-profiling/SKILL.md` | 65473 | MIT | `sources/coreyhaines31--competitor-profiling.md` |
| [alirezarezvani/claude-skills](https://github.com/alirezarezvani/claude-skills) | `research-ops/skills/interview-mapper/SKILL.md` | 31112 | MIT | `sources/alirezarezvani--research-ops-interview-mapper.md` |
| [RefoundAI/lenny-skills](https://github.com/RefoundAI/lenny-skills) | `skills/continuous-discovery/SKILL.md` | 1620 | MIT | `sources/refoundai--continuous-discovery.md` |
| [RefoundAI/lenny-skills](https://github.com/RefoundAI/lenny-skills) | `skills/customer-interviews/SKILL.md` | 1620 | MIT | `sources/refoundai--customer-interviews.md` |
| [RefoundAI/lenny-skills](https://github.com/RefoundAI/lenny-skills) | `skills/roadmap-prioritization/SKILL.md` | 1620 | MIT | `sources/refoundai--roadmap-prioritization.md` |
| [RefoundAI/lenny-skills](https://github.com/RefoundAI/lenny-skills) | `skills/idea-validation/SKILL.md` | 1620 | MIT | `sources/refoundai--idea-validation.md` |
| [RefoundAI/lenny-skills](https://github.com/RefoundAI/lenny-skills) | `skills/defining-icp/SKILL.md` | 1620 | MIT | `sources/refoundai--defining-icp.md` |

All sources are MIT licensed; full text and copyright notices in [`/THIRD-PARTY-NOTICES.md`](../../THIRD-PARTY-NOTICES.md).

---

## Repository pack (PD-20) — verified 2026-12-10

Twenty links, chosen by hand and checked on the date above. They are pointers, not endorsements: nothing here was executed, and no licence assumption is safe until you read the repository's own file.

| # | Repository | What it is | Licence | State |
|---|---|---|---|---|
| 1 | [user-research-skill](https://github.com/cookiy-ai/user-research-skill) | Agent skill | MIT | active |
| 2 | [Product-Manager-Skills](https://github.com/deanpeters/Product-Manager-Skills) | Agent skill | NOASSERTION | active |
| 3 | [formbricks](https://github.com/formbricks/formbricks) | Framework / library | NOASSERTION | active |
| 4 | [plane](https://github.com/makeplane/plane) | Framework / library | AGPL-3.0 | active |
| 5 | [posthog](https://github.com/PostHog/posthog) | Framework / library | NOASSERTION | active |
| 6 | [excalidraw](https://github.com/excalidraw/excalidraw) | Framework / library | MIT | active |
| 7 | [nocodb](https://github.com/nocodb/nocodb) | Framework / library | NOASSERTION | active |
| 8 | [umami](https://github.com/umami-software/umami) | Framework / library | MIT | active |
| 9 | [analytics](https://github.com/plausible/analytics) | Framework / library | AGPL-3.0 | active |
| 10 | [openreplay](https://github.com/openreplay/openreplay) | Framework / library | NOASSERTION | active |
| 11 | [drawio](https://github.com/jgraph/drawio) | Framework / library | Apache-2.0 | active |
| 12 | [survey-library](https://github.com/surveyjs/survey-library) | Framework / library | MIT | active |
| 13 | [awesome-analytics](https://github.com/onurakpolat/awesome-analytics) | Curated catalogue | MIT | active |
| 14 | [awesome-product-management](https://github.com/dend/awesome-product-management) | Curated catalogue | CC0-1.0 | active |
| 15 | [growthbook](https://github.com/growthbook/growthbook) | Framework / library | NOASSERTION | active |
| 16 | [astuto](https://github.com/astuto/astuto) | Framework / library | AGPL-3.0 | archived |
| 17 | [QualCoder](https://github.com/ccbogel/QualCoder) | Framework / library | LGPL-3.0 | active |
| 18 | [logchimp](https://github.com/logchimp/logchimp) | Framework / library | NOASSERTION | active |
| 19 | [nurijanian-skills](https://github.com/gnurio/nurijanian-skills) | Agent skill | MIT | active |
| 20 | [taguette](https://github.com/remram44/taguette) | Framework / library | BSD-3-Clause | active |

Roles that draw on this pack: `A1` `A2` `A3` `A4` `A5` `A6` `B1` `E1` `E2` `E6` `F1` `F2` `F6` `G3` `H1` `H5`.

Ask the whole directory with `skillrouter ask "…"`, or call the `search_repositories` MCP tool.
