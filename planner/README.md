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

## The product

The engine is the judgement; the product is the thing you can hand to somebody. `python3 -m planner
serve` starts it on `http://localhost:8090`:

```
/            the app        describe the idea, answer what you know, get the plan, edit nothing
/play        the playground the same engine with no account and no model — the open page
/api/…       JSON           the same operations, for a client you write yourself
```

**Accounts.** Email and password, hashed with pbkdf2 (210 000 rounds); the session is a random token
in an `HttpOnly; SameSite=Lax` cookie whose SHA-256 is what the database stores, so a copy of the
database is not a set of working logins. Registration is capped at 6 accounts an hour per address by
default (`PLANNER_REGISTER_LIMIT`), generating at 8 per 10 minutes, sign-in at 10 per 15 minutes.

**What the model writes.** Every plan is computed by the deterministic engine first — archetype,
tiers, the areas that apply, gates, roles, risks, the ordered first actions. Then the model writes
twelve sections *inside* that frame: summary, use cases, scenarios, flows, business model, logic,
data, UX and screens, system shape, risks, delivery, metrics. It is given the plan, the areas and
their evidence requirements, and a rule: use only what the plan established, no market size, no
competitor names, no prices, no invented dates, no legal conclusions. A section that names a fact the
plan did not supply is the model's error, and the plan says which sections are model-written.

**The plan asks, you answer, the plan changes.** Every version ends with two or three questions it
cannot answer from the idea — `POST /api/versions/{id}/clarify`, cached in the version so asking twice
is one call. With a model configured they are written against *this* plan ("you said payments — who
settles a dispute?"); without one they are the plan's own unresolved questions, and those come with
the engine's own options, so an answer actually moves the scope. The page shows them above the
overview; answering writes a new version and the two can be diffed. A generation takes ~15 s and the
progress bar names what it is doing ("section 7 of 12 · risks").

**A section you do not like can be rewritten.** `POST /api/versions/{id}/sections/{key}` writes that
one section again and stores the result as a *new* version — the old plan is never overwritten, so
"what did the rewrite change" is a diff, not a memory. It costs one credit and needs a model; on a
framework-only deployment the button is not shown, because there is nothing to rewrite with.

**Keyless models.** A local gateway — FreeLLMAPI, LiteLLM, Ollama, vLLM — needs no key:
`PLANNER_AI_BASE_URL=http://127.0.0.1:31415/v1` and a list of model ids. Free endpoints fail in the
ways free things do, so the planner is built for it:

```console
$ PLANNER_AI_BASE_URL=http://127.0.0.1:31415/v1 PLANNER_AI_MODEL=kilo,ovh,horde \
  python3 -m planner ai --models --probe
configured:
  provider   openai
  base_url   http://127.0.0.1:31415/v1
  key        none
models the endpoint offers:
  · kilo-gateway/no-key
  · ovh-ai/no-key
  · ai-horde/slow
  kilo-gateway/no-key   answers  1.4s  {"ok": true}
  ovh-ai/no-key         answers  0.9s  {"ok": true}
  ai-horde/slow         fails    30.0s  model endpoint returned 504
verdict: kilo-gateway/no-key answers; put it first in PLANNER_AI_MODEL.
```

Three things make a weak model usable. **A list, not a model:** each is tried in turn and the one that
answered is promoted to the front for the rest of the process, so a 500 from the first is a slow
request, not a dead plan. **`PLANNER_AI_MODEL=auto`** takes the endpoint's own model list and tries
the first few (`PLANNER_AI_ATTEMPTS`, default 4). **Twelve calls, not one:** a small model cannot
emit a 7 000-token JSON object, but it can write the risks section. So each of the twelve is its own
call, and a section that fails stays the framework's own wording — marked per tab in the UI, and
counted in the version header ("9 of 12 sections written by …"). `PLANNER_AI_SECTIONED=0` forces one
call for a strong model.

**When the model is absent or fails.** The page still produces a plan: the twelve sections are
rendered from the framework itself — every area's requirement, evidence, gate, owner and risk, in the
order a person would read them. It is labelled `framework draft`, never presented as model output,
and the reason is stated on screen. A failed call spends no credit.

**Payments are a web thing.** Subscriptions are bought through Stripe Checkout on the web, and the
server never sees a card: it stores a customer id and a status, and a webhook signed with the Stripe
secret is the only thing that grants credits. When Stripe is not configured, nothing can be bought —
the pricing page says so. The installed app (the phone/PWA build) refuses every billing route with
`403` when the client identifies itself as the app, and the pricing page tells the reader to open a
browser. There is no billing SDK in the Android build and no in-app purchase, by design: the store
takes 15–30 % of nothing here, and the same account works on every device it signs in on.

**Data.** One SQLite file (`PLANNER_DB`, default `planner-data/planner.db`) holds accounts, sessions,
projects, versions, jobs and Stripe ids. No analytics, no third-party calls except the model endpoint
and Stripe. Deleting a project deletes its versions; the row is what "your data" means here.

**Deploying it.** Any host with Python 3.11 works — no build step, no node. Set `PLANNER_AI_*` (any
OpenAI-compatible endpoint), `STRIPE_*`, and put it behind TLS: the session cookie is marked `Secure`
when `X-Forwarded-Proto: https`. `planner/.env.example` lists every variable. It is one process with a
SQLite file, which is honest about its ceiling: good for a pilot and a few thousand plans, not a
multi-region service.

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

## Scope is tailored, not fixed

A plan is not the same 65 areas for a bank and for one person with a weekend. The framework's own
tailoring table (`ASSESSMENT.md` Part D) is data in `planner/spec/rules.json`:

```json
"defers": [{"id": "idea-stage-is-not-operations",
            "when": {"q": "stage", "in": ["idea"]},
            "areas": ["O1", "O2", "O4", "O6", "O7", "O8", "O9", "O10", "O11", "O12", "O13"],
            "reason": "At the idea stage the framework should cost one to two days: S1, S2, S10 and gate G0…",
            "source": "ASSESSMENT Part D · By stage (Idea)"}]
```

Four rules govern what a tailoring rule may do: it can move an area the spine or an unanswered
trigger put in scope, a **stated answer always wins** (an area a trigger made required is never
deferred), it may never name one of the seven `never_defers` protects, and it must carry the reason a
reader sees in `deferred_triggers`.

The seven are the source's own "what never scales down", mapped to area ids: **R2** (privacy and
personal data), **T5** (identity, authentication and authorisation), **R9** (continuity and backup),
**O3** (incident management), **R3** (legal, contracts and terms), **P9** (accessibility), **D1**
(team, roles and ownership). A test walks every rule and fails if one of them is named.

What it does, measured on a marketplace plan:

| Answers | Required | Deferred | Why |
|---|---:|---:|---|
| none | 65 | 1 | the spine, minus what no trigger has asked for |
| `team=solo` | 63 | 3 | O12 succession, D2 delivery ceremony |
| `stage=validating` | 64 | 2 | R11 certification, T7 scale testing |
| `stage=building` | 64 | 3 | S9 expansion, O9 international operations |
| `stage=idea` | 56 | 12 | every operational area waits for something to operate |

`stage` is the 24th question, and the only one added since the plans people have saved: it is
additive, so an old plan simply shows it as unanswered, and nothing moves until somebody answers it.
That is the property the tailoring relies on — a test asserts that no plan defers anything for a
question nobody answered.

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
mid-task. `compose_plan` is the third: the same twelve sections, written by the model configured in
the environment of the MCP server, or a framework draft with the reason stated when there is none.

## The plan as work: issues, the catalogue, and a gate that fails a build

A plan read once is a document; a plan that lands in the tracker and the pipeline is a commitment.
Three commands and three endpoints carry it there, and none of them asks a model anything — the
engine is deterministic, so the same plan always produces the same work items.

```console
$ python3 -m planner export plan.json --issues csv --out issues.csv        # one issue per area
$ python3 -m planner export plan.json --issues md --unknowns --out board.md # plus the open questions
$ python3 -m planner export plan.json --stack --out stack.md               # roles → catalogue rows
$ python3 -m planner gate plan.json --register register.json --require G0,G1
gate G0 is not open: Problem: nothing recorded for this item; …
refusing: G0 not open                                                      # exit 1
```

**Issues** carry the framework's own requirement and the evidence that closes it, so the ticket does
not outsource the thinking to whoever picks it up: `title` (`S2 · Problem and evidence`), `body`
(requirement, why it applies, acceptance, risks, the evidence-register key and the checklist), and
`labels` (`plan`, gate, area, `role:<id>`, `evidence`, and `question` for an unanswered one). CSV
imports into Linear, Jira and GitHub Issues without a mapping step; Markdown is a readable board;
JSON is for scripts.

**Stack** joins each role the plan holds accountable to the catalogue's rows for that role, ranked by
quality and verification date. Every row carries its URL, licence and maintenance state, and the
report says what it is: a listing, not an endorsement, with licences as declared and nothing run.
`--permissive` drops copyleft when something will be redistributed.

**Gate** turns the review into an exit code: it prints the review, names the first blocked item and
its reason, and exits non-zero. The reusable workflow `plan-gate.yml` runs exactly that in CI, so
"G3 is signed off" is a fact in the pipeline rather than a sentence in a deck.

In the product, the same three are the Export tab: issues as CSV, Markdown or JSON (with the open
questions if you want them), the roles-and-catalogue table, and the evidence register download.

**What-if** comparisons answer "what happens if we narrow it?" without spending anything: post the
answers you are considering to `/api/versions/<id>/variants` and the engine plans under them, then
diff — areas entering or leaving scope, what is deferred, which questions close, tiers that move.
It is the same engine as the real plan, so the preview cannot be kinder than the outcome. Three
variants per request; nothing is written and no credit is spent.

**Ask the plan** (`planner/ask.py`) answers a question from the plan's own text — area requirements,
evidence, risks, roles, gates and composed sections — and shows the source of every passage. There is
no model in the path: the answer is a quotation, so it can be checked by opening the area it came from,
and when nothing matches the answer is "the plan does not say", which is the most useful thing a
planning tool can tell you. `POST /api/versions/<id>/ask {"question": "..."}`.

**Templates** (`planner/templates.py`) are ten curated starting points — marketplace, internal tool,
subscription, health, AI-assisted, payments, consumer mobile, developer tool, education, analytics —
each with the answers that go with it and the scope the engine actually produces for it, computed at
request time. Curated and tested, not a gallery: supply before a marketplace.

**A team** is a project shared by email: the owner invites an address, and whoever registers with it
sees the project in their list with the role they were given. Teammates read every version, its
digest, issues and exports, and comment on it — comments carry the area id so a remark lands on P4 and
not "the plan". They cannot generate, clarify, rewrite or invite: the write keys stay with the owner.
Every one of those events — generation, invitation, comment, link, signature, review — lands in
`/api/activity`, which is what makes "who changed this and when" answerable without a meeting.

**A compliance starter pack** (`planner/compliance.py`) is four documents a team has to complete —
DPIA, data map, WCAG 2.2 AA checklist, ASVS checklist — pre-filled from what the plan obliges: the
data entities this version recorded, the risks the framework already names for R2/R1/R4/R9/R10, the
role who must sign each one, and every gap marked TODO and counted. It says on every page that it is
not legal advice and not a certification; the honest measure is the number of rows still open.
`planner compliance plan.json --dir docs/compliance`, or `GET /api/versions/<id>/compliance`.

**A digest** (`planner/digest.py`, and the card at the top of the app's Overview) is the plan
answering "is this still true?" from the saved register: gates open or not, items absent, items
open past their date, evidence older than 180 days, what moved since the previous version, and who
has signed. No register means it says so — it will not invent a green light. `planner digest plan.json
--register register.json --previous plan-1.json --md digest.md`, or `GET /api/versions/<id>/digest`.
The register itself is now stored with the version when a review is saved, so this page and the next
reader look at the same evidence.

**A link someone can open** (`planner/product/share.py`) is a read-only page rendered on the
server: it opens in a mail client, on a phone and on paper, needs no account and cannot edit
anything. Whoever you send it to can record a decision — name, role, approve or changes-requested,
a note, a timestamp — against that exact version. The owner sees opens, decisions and who made
them, and can close the link; a closed link is a 404 with an explanation, not a silent failure.
Sign-off is a record that someone read it, and the page says so: it is not a legal signature.

```
GET  /api/versions/<id>/issues?format=json|csv|md[&unknowns=1]
GET  /api/versions/<id>/stack[?limit=3&permissive=1]
POST /api/versions/<id>/variants   {"variants": [{"name": "home first", "answers": {"markets": "home"}}]}
```

## Browser UI

Two surfaces, one engine. `/` is the product above; `/play` (or `serve --playground`) is the open
page, and `serve --playground` starts only that one — no accounts, no database, no model.

```console
$ python3 -m planner serve --playground   # http://localhost:8090/play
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

## Skills

The skill generator answers a different question from the planner: not "what does this app need" but
"what do *you* need to learn to be able to do this". Three inputs — background, goal, hours a week —
and one deterministic path out.

```console
$ python3 -m planner skills                                  # 50 skills, 463 repositories, verified date
$ python3 -m planner skills --background data --goal build --hours 12
$ python3 -m planner skills --plan /tmp/plan.json            # what a saved plan needs
$ python3 -m planner skills --background creative --goal freelance --hours 8 --language TypeScript --json path.json
```

**Where the data comes from.** `tools/ai_skills_source.py` holds the 50 skills — the 20 the brief
named, 30 more across applied AI (vector search, recommenders, causal inference, forecasting,
reinforcement learning, graph ML), operations (document ops, finance ops, CRM, support, marketing
analytics, messaging, knowledge management) and hard domains (geospatial, IoT, robotics, climate,
education, science) — each with a candidate list of repositories. `tools/build_ai_skills.py` asks the
GitHub GraphQL API about every candidate, drops anything missing, archived or too thin, keeps the
first ten that survive, and writes `planner/data/ai-skills.csv` with the licence, language, stars,
last push and the day it was verified. `--check` re-reads that CSV offline and fails if it disagrees
with the source: a header, a skill id, a duplicate, an archived row, a date that is not a date.

**How a path is chosen.** Tiers (`F` foundation, `E` engineering, `A` application, `S` assurance)
weight a skill, the background and goal multiply it, and a per-goal spine (`SPINE`) makes sure the
first thing you learn is the thing that unlocks the rest. Then:

1. **A budget, not a wish list.** `automate` gets ~100 hours, `govern` 120, `freelance` 150, `build`
   180, `job` 200. The generator stops when the budget is spent, and never starts a second
   60-hour skill while the first is unfinished.
2. **Prerequisites first.** Closure pulls in what a chosen skill depends on and orders phases so
   nothing appears before its prerequisite — or is skipped entirely if you said you know it.
3. **Phases you can act on.** Foundations, Applied, Proof: each phase sums to its own hours, each
   carries one build task, and the total adds 35% for building the proof.
4. **What to skip, and why.** Three skills that score lowest *for your goal and background* are
   named with the reason, so the path is a decision rather than a list of everything.

`weeks = ceil(hours / hours_per_week)`, and a test checks that for every background, every goal and
several diaries. Same inputs, same path, byte for byte — no model, no key, no account.

**In the product.** `GET /api/skills` (public) returns the atlas summary and the background/goal
lists; `POST /api/skills/plan` computes a path (30 requests per 10 minutes per IP); `GET
/api/versions/<id>/skills` returns the five skills that serve the most of *that* plan's required
areas, each with two repositories. The page at `#/skills` does the same without an account, and every
saved plan gets a "What to learn to build this" card on its overview.

**What it will not do.** It will not invent a repository: 27 of the 50 skills have fewer than ten
live repositories, and the CSV and the page both say "short of ten" instead of padding. It will not
audit code: a licence is GitHub's `spdxId`, and `NOASSERTION` means exactly that. And it will not
promise a job: 34 weeks at 10 hours a week is an estimate of workload, not an outcome.

## Adding a rule

1. Find the trigger in `app-planning/ASSESSMENT.md` (Part B) and the areas it obliges in `MASTER.md`.
2. Add an entry to `planner/spec/rules.json` with `when`, `areas`, `reason` and `source`.
3. Run `python3 -m unittest planner.tests.test_planner` — the suite fails if you name an area, a
   question or a source that does not exist, or if answering the question fails to move the plan.

## Sharing, expiry, and leaving

A review link is a credential, so it has a life: `POST /api/versions/<id>/share` takes `days`
(default 30, `0` for a link that does not expire, 365 maximum) and the listing shows the date it
stops. Two ways to end one, because they mean different things:

- `POST /api/shares/<token>/close` stops the link and **keeps** the decisions recorded against it —
  a client signed that version, and the record is the point.
- `DELETE /api/shares/<token>` revokes it: the link and its signatures go.

Both are owner-only and both are audited. A closed or expired link answers `410` with a page that
says which it is, rather than a 404 that pretends it never existed. A sign-off records the name, the
role, the decision, the address if given, and the IP the request came from.

The account is the user's too:

```console
GET    /api/account/export   # one JSON file: profile, projects, every version, comments, shares,
                             #   signatures, events, daily counters — no password, no hashes
DELETE /api/account          # {"password": "..."} — the password, not the session, is the proof
GET    /api/account/usage    # per-day counters the account can read about itself
```

Deleting is a delete, not a flag: sign-offs and share tokens first (they carry no foreign key to a
user), then the user, which cascades to sessions, projects, versions, jobs, comments and members.

**Storage is versioned.** `SCHEMA_VERSION` and `Store._migrate` bring an older SQLite file up in
place, with an idempotent `PRAGMA table_info` check per column, so a file written before share
expiry existed opens with its rows intact and its `PRAGMA user_version` current. `planner/tests/test_storage.py`
builds a v1 file and proves it.

**The dev switch cannot ship.** `PLANNER_ALLOW_DEV_BILLING=1` grants Pro without money. If
`PLANNER_ENV` is `production` or `staging`, `serve` refuses to start rather than give the product
away. On a laptop, leave `PLANNER_ENV` unset.

## What it will not do

- **No market facts.** No market size, competitor list, price, growth rate or user count is invented.
  The planner has no data for those and says so; the plan asks you for the evidence instead.
- **No dates as evidence.** A gate opens on artefacts, not on a Friday. The only dates in a plan are
  the generation date and the catalogue verification date.
- **No legal advice.** GDPR and the Nigeria Data Protection Act 2023 are named where they apply,
  because leaving either out would be wrong. What binds you is a lawyer's answer, not this file.
- **No claim of completeness.** 72 areas is an opinionated spine, not a proof. If your product has a
  ramification none of them covers, that is a gap in this planner — and worth an issue.

## Lint and types

```console
$ pip install ruff mypy
$ ./bin/lint            # ruff check . && mypy
```

Ruff runs over the whole repository with a defect-finding set (`F`, `E4/E7/E9`, `B`, `UP`, `C4`,
`SIM`) rather than a style religion; the exceptions are per-file and commented in `pyproject.toml`.
Mypy checks the modules whose contracts are worth holding — the atlas, the store, billing, auth and
the atlas builder — while the engine is imported silently, because its data is a document tree and
typing it would produce forty errors about the same shape. CI runs both before the tests.

## Tests

```console
$ python3 -m unittest discover -s planner/tests -t .   # 237 tests, engine to product
$ python3 -m unittest router.tests.test_router         # includes plan_app, compose_plan, review_plan
$ (cd app && npm test)                                 # the pages, in a DOM
```

The suite covers four things: the **engine** (classification, tiers, applicability, gates, roles),
**review** (every E/D/O/X rule and every expiry), **diff** (scope, tiers, questions, ownership), and
the **surface** (CLI, HTTP API, MCP tool, rendered document). It checks the inputs as hard as the
output: every rule points at a real area, question
and source; every synonym points at a real archetype; every area lands in exactly one state; every
required area has a reason; gates never mention out-of-scope areas; tiers stay in range; unknown
answers are rejected; the same idea plans identically twice; the rendered document contains no
placeholder and always states its limits.

The product has its own suite (`planner/tests/test_product.py`) that speaks HTTP to a real server on a
throwaway database: registration, sign-in, the cookie, cross-origin refusal, rate limits, a full
generation through the job queue, versions and diffs, Markdown and the review register, a fake model
that returns good and malformed JSON, credit spending, and signed Stripe webhooks — including the
unsigned one, which must not grant anything. `app/tests/planner-product-ui.test.mjs` drives the page
itself in jsdom against those same payloads, so a section that stops rendering fails CI.
