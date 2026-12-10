# The app planner

An idea in, a plan out.

You type one sentence — *“a marketplace where farmers sell produce to restaurants, with delivery and
payments”* — and get back the plan that sentence implies: which of the 72 planning areas apply and
which do not, what evidence each one needs before it counts as answered, which gate that evidence
serves, who is accountable, what usually kills this kind of product, and every question nobody has
answered yet.

It is deterministic. The same idea and the same answers always produce the same plan, which is why
plans can be diffed, reviewed and held to. It runs from this checkout — the engine reads
`app-planning/` directly rather than a bundled copy, so the plan and the argument it rests on can
never be different versions of each other.

```console
$ python3 -m planner "a marketplace where farmers sell produce to restaurants, with delivery and payments"
Archetype: Two-sided marketplace (close call)
Profile:   C3 · A2 · P5
Scope:     65 required, 7 conditional, 0 deferred
...
$ python3 -m planner plan "same idea" --set scale=millions --md plan.md --json plan.json
$ python3 -m planner serve --port 8090        # browser UI on http://localhost:8090
```

## Why this is not a checklist generator

A checklist says “consider accessibility”. A plan says: this area applies to *your* product, here is
the evidence that closes it, here is the gate it blocks, here is the person who signs it, and here is
what happens if it is skipped — quoted from `app-planning/MASTER.md`, not invented.

Four decisions carry most of the difference.

**1 · The archetype is a prior, not a verdict.** The atlas rates *Two-sided marketplace* at C4/A3
because that is what marketplaces look like at their most serious. Planning a two-city pilot at C4/A3
wastes money on the wrong things. So the tier comes from what the answers oblige, and when the atlas
disagrees by two steps or more the plan says so in words rather than silently picking one.

**2 · Assumptions are labelled with the word that triggered them.** “payment” in your sentence makes
the planner assume money moves and financial data is held. That assumption is printed, with its
evidence, in its own section — and changing it re-plans.

**3 · Conditional is a state, not a hedge.** An area whose trigger nobody has met is *deferred*, and
the plan writes the sentence that would bring it back. Deferred is a decision; it is not the same as
forgotten, and it is certainly not the same as “maybe”.

**4 · Unknowns have owners and ways to close.** Every unanswered question ships with the specific
move that closes it — “get one real device from the audience in your hands, or a network trace from
where they use it” — because an unknown with no next action is a decision made by default.

## How the data flows

```
app-planning/MASTER.md        72 areas × 9 fields ─┐
app-planning/GATES.md         8 gates, evidence  ──┤
app-planning/profiles/atlas.csv 85 archetypes    ──┼─► planner/extract.py ─► Planner (engine)
app-planning/roles/ownership.csv 72→role map     ──┤                             │
planner/spec/questions.json   23 questions       ──┤                             ├─► render.py ─► Markdown
planner/spec/rules.json       24 trigger rules   ──┘                             └─► web/server.py ─► UI
router/data.py                53 roles, 14 packs, 267 repositories ──────────────┘
```

`extract.py` fails loudly if a source document changes shape — 72 areas, 8 gates, 85 archetypes and
23 questions are asserted, not hoped for. Nothing in `planner/` is a second copy of the knowledge: the
rules file cites the document and section each rule comes from, so you can diff the code against the
argument.

## The plan object

`Planner().plan(idea, answers)` returns one dict, and every consumer (CLI, Markdown, API, MCP tool)
reads that dict:

| Key | What it holds |
|---|---|
| `archetype` | name, family, the atlas definition, the classic failure, scored candidates, confidence |
| `profile` | C/A/P tiers with reasons, the atlas tier, and a note when the two disagree |
| `inferred` | question id → assumed value + the evidence word from the idea |
| `area_states` | all 72 areas → `required` / `conditional` / `deferred` |
| `reasons` | why a required area is in scope |
| `conditional`, `deferred_triggers` | what would fire an area, or bring it back |
| `focus`, `light` | areas that carry the product; areas where a brief is enough at this complexity |
| `gates` | the 8 gates with rows tagged by the areas in your plan, and which are blocked |
| `roles`, `coverage` | accountable roles with shares; engaged capability domains, opener repositories, gaps |
| `risks`, `unknowns`, `actions` | classic failure + area risks; unanswered questions with how to close; ordered first actions |

## Questions and answers

23 questions, 22 transcribed from Part B of `app-planning/ASSESSMENT.md` plus one (`scale`) that
exists because the atlas tiers are aspirational and something had to moderate them.

```console
$ python3 -m planner questions "a mobile game for children"
[nature ] core  What is this, structurally?
                options: consumer, internal, b2b, marketplace, platform, infrastructure
                inferred from the idea: consumer ("game")
```

Answers are validated: an unknown question id or a value that is not an option is an error, not a
silent default. The API, the CLI and the MCP tool all reject them the same way.

## The plan is the beginning, not the deliverable

A plan that is generated once and framed is a document nobody opens twice. So the plan is a file you
keep, review and re-generate:

```console
$ python3 -m planner plan "a marketplace where farmers sell produce" --json plan.json
$ python3 -m planner review plan.json --template > register.json     # every item this plan is judged on
$ $EDITOR register.json                                             # what is true, with artefacts and dates
$ python3 -m planner review plan.json --register register.json --md review.md
0 open · 1 with conditions · 7 blocked · 0 failed — first gate not open: G1
$ python3 -m planner plan "…" --json next.json --set scale=millions
$ python3 -m planner diff plan.json next.json
```

**Review** applies the rubric in `app-planning/GATES.md` instead of a score: each required item is
**E** evidenced, **D** decided but not verified, **O** open with an owner and a date, or **X** absent.
A gate opens when nothing is X and no O item is on the critical path. Four rules from that document
are enforced literally, because they are the ones a meeting erodes first:

| Rule | What the reviewer does |
|---|---|
| Evidence must be linkable | an artefact with no date is X, not E; an evidence date in the future is refused |
| Unknown is allowed, undated unknown is not | an O item without an owner *and* a date is X |
| Self-signing only at G0–G2 | G3 onward cannot pass without a reviewer who did not build it |
| Conditions expire | an expired waiver fails the gate and says so first |

Evidence older than 180 days still counts, but opens the gate *with a condition* to re-confirm — the
framework's own rule that a passed gate is not a permanent state.

```json
{
  "items": {
    "G0/Problem": {"state": "E", "artefact": "Interview themes, 12 interviews", "url": "https://…",
                   "date": "2026-12-08", "owner": "PM", "critical": false}
  },
  "gates": {"G3": {"reviewer": "Ada (did not build it)", "reviewed_on": "2026-12-09"}},
  "waivers": [{"gate": "G3", "item": "Privacy", "gap": "no DPIA yet", "why": "pilot, no production data",
               "control": "read-only sandbox", "owner": "DPO", "closes": "2027-01-15"}]
}
```

**Diff** compares two saved plans exactly — plans are deterministic, so a tier that moved is a
decision that changed, not a model's mood. It reports tiers with their reasons, areas that entered or
left scope, questions resolved or opened, ownership shifts, and gate evidence added or dropped.

Both are also MCP tools (`review_plan`, `diff_plans`), so an agent can hold a plan to its own evidence
mid-task.

## Browser UI

```console
$ python3 -m planner serve            # http://localhost:8090
```

No build step, no framework, no second implementation: the page posts `{idea, answers}` to
`/api/plan` and renders the plan the Python engine returns. It shows the archetype and its rivals,
the tier cards with their reasons, the labelled assumptions, every area with its evidence and
accountable role (filterable by state and text), the gates, role load, capability gaps, risks,
unanswered questions and the ordered first actions. Markdown and JSON download from the header.

The idea and your answers stay in `localStorage`, so a reload returns to the same plan. They never
leave the machine the server runs on.

Server tests drive the same endpoints the browser does (`planner/tests/test_web.py`), so a broken
route fails CI without a headless browser.

## Adding a rule

1. Find the trigger in `app-planning/ASSESSMENT.md` (Part B) and the areas it obliges in `MASTER.md`.
2. Add an entry to `planner/spec/rules.json` with `when`, `areas`, `reason` and `source`.
3. Run `python3 -m unittest planner.tests.test_planner` — the suite fails if you name an area, a
   question or a source that does not exist, or if answering the question fails to move the plan.

## What it will not do

- **No market facts.** No market size, competitor list, price, growth rate or user count is invented.
  The planner has no data for those and says so; the plan asks you for the evidence instead.
- **No dates as evidence.** A gate opens on artefacts, not on a Friday. The only dates in a plan are
  the generation date and the catalogue verification date.
- **No legal advice.** GDPR and the Nigeria Data Protection Act 2023 are named where they apply,
  because leaving either out would be wrong. What binds you is a lawyer's answer, not this file.
- **No claim of completeness.** 72 areas is an opinionated spine, not a proof. If your product has a
  ramification none of them covers, that is a gap in this planner — and worth an issue.

## Tests

```console
$ python3 -m unittest discover -s planner/tests -t .
$ python3 -m unittest router.tests.test_router        # includes the plan_app MCP tool
```

The suite covers four things: the **engine** (classification, tiers, applicability, gates, roles),
**review** (every E/D/O/X rule and every expiry), **diff** (scope, tiers, questions, ownership), and
the **surface** (CLI, HTTP API, MCP tool, rendered document). It checks the inputs as hard as the
output: every rule points at a real area, question
and source; every synonym points at a real archetype; every area lands in exactly one state; every
required area has a reason; gates never mention out-of-scope areas; tiers stay in range; unknown
answers are rejected; the same idea plans identically twice; the rendered document contains no
placeholder and always states its limits.
