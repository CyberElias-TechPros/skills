---
name: app-planning
description: Use when planning, scoping, reviewing or pressure-testing any app — consumer, B2B, marketplace, internal, regulated, AI-first, global or single-market. Includes a profile system (20 axes, 85 archetypes, complexity/assurance/purpose tiers), a six-layer 72-area framework with nine fields per area, an assessment instrument that determines which requirements apply, ten registers, seven evidence gates, eight specialist checklists and ten document templates.
---

# App Planning Master System

A reusable system for planning an app from first idea to retirement — independent of industry,
business model, platform, team size or regulatory regime. The app being planned determines which
requirements apply; the system determines **how you find them and prove them**.

This is not a longer checklist. It is a set of instruments that produce decisions, evidence and
owners:

| Instrument | File | Purpose |
| --- | --- | --- |
| Master framework | [`MASTER.md`](MASTER.md) | 72 areas in six layers, each with nine fields |
| Profiling | [`PROFILING.md`](PROFILING.md) | 20 axes, three tiers (complexity, assurance, purpose), weights per tier |
| Archetypes | [`ARCHETYPES.md`](ARCHETYPES.md) + [`profiles/atlas.csv`](profiles/atlas.csv) | 85 software archetypes with tiers, deep areas and classic failure modes |
| Assessment | [`ASSESSMENT.md`](ASSESSMENT.md) | Classifies the app, fires conditional areas, finds unknown requirements |
| Gates | [`GATES.md`](GATES.md) | G0–G7 evidence criteria, waivers, readiness rule |
| Registers | [`REGISTERS.md`](REGISTERS.md) + [`registers/`](registers/) | Ten working registers with a shared ID scheme and traceability chain |
| Specialist checklists | [`CHECKLISTS.md`](CHECKLISTS.md) | Eight verification passes, by discipline |
| Roles and competencies | [`roles/`](roles/README.md) | 53 roles with skills, depth ladders and failure modes; area ownership matrix; necessity by stage; hire/fractional/buy rules |
| Templates | [`templates/`](templates/) | Brief, PR/FAQ, spec, architecture, ADR, threat model, test plan, launch, runbook, retirement |
| Standards map | [`STANDARDS.md`](STANDARDS.md) | Which real standards govern each domain, and which actually bind a small team |
| Instruments catalogue | [`INSTRUMENTS.md`](INSTRUMENTS.md) | Every document, method, model and forum beyond the checklist |

**Running the instruments by hand is optional.** [`planner/`](../planner/README.md) applies them to an
idea: one sentence in, and the profile, the areas that apply, the evidence each needs, the gates, the
roles, the risks and the unanswered questions come out — deterministically, from these files.

## The six layers

| Layer | Areas | Count | Question |
| --- | --- | --- | --- |
| 1 Strategy and viability | S1–S10 | 10 | Should this exist, for whom, and can it pay for itself? |
| 2 Product definition and experience | P1–P12 | 12 | What does it do, and how does a person move through it? |
| 3 Technical and data architecture | T1–T13 | 13 | How does it work, and what does it cost to run? |
| 4 Trust, risk and governance | R1–R12 | 12 | What could go wrong, who is accountable, what is the law? |
| 5 Delivery and market launch | D1–D12 | 12 | Who builds it, how is quality proven, how does it reach people? |
| 6 Operations and evolution | O1–O13 | 13 | How does it stay alive, improve, and eventually stop? |

Every area carries the same nine fields — Purpose, Requirement, Options, Depends on, Risks, Owner,
Evidence, Acceptance, Lifecycle — so the same interview works on a food-delivery app and a
clinical records system.

`U` marks universal areas: every app must decide them. `C` marks conditional areas: they fire on a
named trigger, which `ASSESSMENT.md` determines. **"Not applicable" is only valid when it names the
trigger that did not fire.**

## How to run it

**1 · Profile (half a day).** Score the 20 axes in `PROFILING.md`, match one to three archetypes in
`ARCHETYPES.md`, and set the three tiers — **complexity** (how much engineering), **assurance** (how
much proof and liability), **purpose depth** (tool, workflow, record, action, intelligence,
platform). Answer the 28 questions in `ASSESSMENT.md` to fire the conditional areas. Output: a
Profile Card, a working set with depth labels, and an unknown list. Re-run at every gate and diff —
especially after any change to harm, data, money, content, decision authority or autonomy.

**2 · Frame the thesis (1–2 days).** Write the brief (`templates/brief.md`) and the PR/FAQ
(`templates/prfaq.md`). Populate the assumption register with the ten assumptions that could end
the project, each with a test, a cost, a date and a kill criterion.

**3 · Validate before specifying (1–3 weeks).** Test the top assumptions in cost order. Land at
**G0** with interview evidence, then **G1** with unit economics, a pricing intent and confirmed
approval lead times.

**4 · Specify (1–2 weeks).** Specification, architecture description, threat model, data inventory,
and the decisions that are expensive to reverse — each with an ADR. Name the accountable role for
every area using [`roles/ownership.md`](roles/ownership.md); an area with no name is an orphaned
area. Land at **G2** and **G3**. G3 is the last cheap place to stop.

**5 · Build with the loop closed.** Both registers and the definition of done run continuously. No
release without accessibility, instrumentation and error states — they are not a later pass.

**6 · Assure, then launch.** Run the eight specialist checklists. Land at **G4** (works, safely) and
**G5** (can face strangers). Record go/no-go with a named rollback owner.

**7 · Operate, evolve, retire.** **G6** monthly for a quarter, then quarterly. **G7** decides
continue, pivot, transfer or wind down. The retirement plan is written at G5, not at failure.

Total effort for a first pass, honestly: **two to four weeks of planning for a two-person team**,
spread across the first two months rather than done up front. A solo founder on a two-week utility
should run the seven-step sequence at roughly a tenth of that depth — allowed, provided the
conditional areas still fire and the seven never-skipped items below still happen.

## The seven things that never scale down

Personal data handling · authentication and authorisation · backup and restore · an incident
contact path · terms and privacy notice · accessibility of the core loop · a named owner for every
area. Smaller in scope for a small app; never optional in kind.

## How an area closes

- **Universal areas** close with evidence, never silence.
- **Conditional areas** close with evidence or with a recorded trigger check: which question was
  asked, what the answer was, who confirmed it.
- Three states: *open* (no decision), *decided* (recorded, not yet implemented), *closed*
  (acceptance evidenced). Gates care about the difference between the last two.
- "We deliberately decided not to" is a valid closure — if the decision, reason and owner are in
  the decision register.

## Registers, not prose

Ten registers carry the state: assumptions, decisions, requirements, risks, dependencies, vendors,
data inventory, controls, changes, incidents. Every row carries an area ID from `MASTER.md`, and
every gate asks the same question: **can you show me the row?**

The chain is `ASM → DEC → REQ → verification`, with `RSK` and `CTL` attached. A requirement with no
verification is a preference; a risk with no trigger is a worry; a control with no evidence is a
claim.

## What makes this different from a checklist

1. **Nine fields per area.** Purpose and Options force a decision; Owner and Acceptance force
   accountability; Lifecycle prevents "done" from meaning "forgotten".
2. **Conditional areas.** Financial-services compliance, medical validation and real-time
   collaboration fire only when the assessment says so — but they fire loudly.
3. **Gates with a rule, not a score.** No weighted percentages to argue about; an item is
   evidenced, decided, open-with-owner, or absent. Absent blocks.
4. **A discovery engine.** Sixteen systematic sources for requirements you did not know existed
   (`ASSESSMENT.md` Part C) — because no fixed list can anticipate every app.
5. **A stated limit.** The framework does not claim completeness; it claims a method for finding
   what is missing, and it says so in its own files.

## Mapping from the original 12-area checklist

The twelve areas this system grew from are fully absorbed; nothing was dropped, only deepened.

| Original area | Now lives in |
| --- | --- |
| 1 Vision and strategy | S1–S10 |
| 2 Users and research | S2, S3, P1, P2, P9, ASSESSMENT Part C |
| 3 Business and finance | S5, S6, O5, D4 |
| 4 Features and requirements | P3, P4, P5, P6 |
| 5 Experience and design | P6–P11 |
| 6 Data and content | T3, T10, P10, P11, R2, R8 |
| 7 Technology | T1–T13 |
| 8 Security, privacy and legal | R1–R5, R10, R12 |
| 9 Automation and integrations | T4, P7, R6, O1, O3 |
| 10 Testing and release | D5, D6, D7, G4, G5 |
| 11 Marketing and growth | S4, D8, D9, D10, O7 |
| 12 Operations and evolution | O1–O13 |

## Operating principles

- **Decide, or record that you have not decided.** An undated unknown is the only real failure mode.
- **Tier by irreversibility, not by category.** What is expensive to reverse goes first, whatever
  layer it sits in.
- **Evidence beats consensus.** A test that costs less than the decision it informs is always worth
  running.
- **The gate is not the deadline.** Dates move; evidence does not.
- **Write the ending first** — the retirement plan, the rollback, the kill criterion — then build
  towards it. Systems that can stop safely are the only ones that can scale safely.

## Anti-patterns

Checklist theatre (all boxes, no documents) · symmetric detail (as much time on incident response
as on pricing) · research that confirms · launching on a date instead of a gate · security and
legal deferred as "later" · assuming retention · a plan nobody can query because it lives in prose
and someone's head.
