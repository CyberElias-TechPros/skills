# Beyond the checklist

A checklist answers one question: **"did we consider it?"** That is coverage. It does not
produce conviction, evidence or decisions. Those come from a different class of object.

Planning has five kinds of instrument besides the checklist, plus one thing that is not an
instrument at all.

| Kind | Answers | Fails when |
| --- | --- | --- |
| **Documents** | "What did we decide, and can someone act on it?" | Written to satisfy a process, read by nobody |
| **Methods** | "How do we know?" | Used to confirm rather than to test |
| **Models** | "What does this actually look like?" | Precise numbers on invented inputs |
| **Forums** | "Who disagrees, and who decides?" | Held after the decision is already made |
| **Contracts** | "What have we promised, and to whom?" | Signed without reading the exit clause |

---

## 1. Documents — artefacts that carry a decision

| Instrument | Question it answers | Length | Earns its place when |
| --- | --- | --- | --- |
| One-pager / concept brief | What is this and why now? | 1 page | Always. If it does not fit on one page, it is not understood yet |
| **PR/FAQ** (write the launch announcement and its FAQs first) | What does success look like to the user, and what must be true for this sentence to be honest? | 2–4 pages | Before any build. The single most underused document in software |
| Lean Canvas / Business Model Canvas | How does value become money? | 1 page | Pre-revenue, or when the model is still a guess |
| Business case / investment memo | Should this be funded, versus the alternatives? | 2–5 pages | When someone else controls the budget |
| PRD (lite) | What are we building, for whom, to what standard? | 3–10 pages | Whenever more than two people build it |
| SRS / BRD | What exactly must the system do, contractually? | 15–40 pages | Regulated, enterprise procurement, or fixed-price agency work |
| Technical design doc / RFC | How will this be built, and what did we reject? | 3–8 pages | Before work that is expensive to reverse |
| **ADR** (architecture decision record) | Why is it like this? | 1 page each | Every irreversible choice. Costs ten minutes; saves six months of "why?" |
| API contract (OpenAPI) | What exactly do we expose? | machine-readable | Any integration, internal or public |
| Data model / ERD + data dictionary | What do we store, and what does each field mean? | 2–5 pages | Before the first migration. Renaming a column later is a project |
| Threat model (STRIDE) | How does this get abused? | 2 pages | Any time you hold personal data or money |
| ROPA / privacy notice / DPIA | What do we process, on what basis, and what are the risks? | 2–10 pages | Legally required in most markets you will launch into |
| RACI / DACI | Who decides, who is consulted, who is informed? | 1 page | The moment there are three people. Unowned areas are wishes |
| RAID log (risks, assumptions, issues, dependencies) | What could break this, and who is watching it? | running | Anything with a launch date |
| Decision log | What did we choose, when, and on what evidence? | running | Always. This is the memory a checklist cannot provide |
| Financial model | What has to be true for this to work? | spreadsheet | Before you spend money on acquisition |
| Pricing sheet + packaging matrix | Who pays what, for which capability? | 1 page | Before the first sales conversation |
| Metrics spec / event taxonomy | What do we measure, and what exactly does each number mean? | 2 pages | Before launch. You cannot reconstruct a funnel later |
| SLO / SLA document | What did we promise about reliability? | 1 page | The first paying customer, or the first organisation |
| Runbook / on-call playbook | What do we do at 3am? | 2–5 pages | Before the first night you are on call |
| Launch checklist, go-live review | Are we actually ready? | 1–2 pages | Every launch, every time |
| Postmortem | What did we learn, and what changes? | 1 page | Any incident someone would call an incident |
| Changelog / release notes | What changed, and why should a user care? | running | Once anyone depends on you |
| Vendor register | What are we dependent on, and what happens if it disappears? | running | From the third dependency onward |

## 2. Methods — how evidence is earned

Ordered roughly by cost per learning.

- **Problem interviews** (The Mom Test discipline): what people *did*, not what they *would* do.
- **Teardown**: three competitors, screenshots, pricing, onboarding — cheap and humbling.
- **Fake door / smoke test**: landing page plus ad spend. Measures behaviour, not politeness.
- **Concierge / Wizard of Oz**: deliver the outcome manually before automating it. Fastest test of whether the value is real.
- **Prototype test**: 5 users, one task, watch the silence.
- **Paid pilot / letter of intent**: the only survey answer that costs the respondent something.
- **Spike**: a timeboxed technical experiment to kill an unknown, then thrown away.
- **Assumption test / RAT**: find the assumption that kills the project if wrong, test that one first.
- **Beta / TestFlight / closed track**: real devices, real networks, real impatience.
- **Dogfooding**: use your own product under your own constraints for a week.
- **A/B test**: one variable, one primary metric, a guardrail metric, and a pre-committed sample size.
- **Staged rollout / feature flag**: ship to 5% and watch, rather than to 100% and hope.
- **Load and chaos test**: 3–5× expected peak; kill a dependency deliberately.
- **Restore drill**: restore the backup and time it. An untested backup is a rumour.
- **Accessibility audit with assistive-tech users**: not a scanner report.
- **Pen test / bug bounty**: before you handle other people's money.

## 3. Models — how you see the thing

- **C4 or arc42 diagrams**: context → container → component. One picture beats a paragraph.
- **ERD plus a state machine** for anything with a lifecycle (subscription, order, booking). Most "impossible" bugs are unspecified states.
- **Journey map / service blueprint**: what the user does, what the system does, what the staff does — on the same timeline.
- **Story map**: scope along the user's journey, so cuts follow user value rather than developer convenience.
- **Wardley map**: where each component sits on the evolution axis. The clearest tool for build-vs-buy.
- **Unit economics sheet**: cost per active user, contribution margin, payback.
- **Cohort retention curves**: the only honest view of whether the product works.
- **Capacity and cost model**: what breaks first at 10×, and what that costs.
- **Weighted decision matrix**: for choices with more than two criteria. Publish the weights before scoring.
- **Risk matrix**: likelihood × impact × detectability, with an owner per cell that matters.
- **Kano model**: which features delight, which are merely expected, which are noise.

## 4. Forums — where decisions get challenged

- **Kickoff alignment**: what we are solving, what we are not, and how we will know.
- **Go/no-go gate review**: evidence against a gate, with someone empowered to say no.
- **Design critique**: weekly, 30 minutes, work in progress only.
- **Architecture / technical review**: before irreversible choices.
- **Security and privacy review**: before handling new categories of data.
- **Launch readiness review**: cross-functional, checklist-backed, with a named rollback owner.
- **Weekly metrics review**: numbers, support themes, incidents.
- **Monthly business review**: margin, churn, roadmap.
- **Quarterly strategy review**: assumptions, gates, kill/pivot.
- **Retrospective / postmortem**: blameless, with one owned change.
- **Steering committee / board update**: the same three slides every time — metric, risk, ask.

## 5. Contracts — what binds you

NDA · SOW / statement of work · MSA · DPA · SLA with credits · ToS and acceptable use ·
IP assignment (founders and contractors) · employment and contractor agreements · open-source
licences and their obligations · subprocessor list · BAA where health data is involved ·
pilot or LOI agreement · referral, affiliate or revenue-share agreement · app-store developer
agreement · data-processing addenda for every vendor that touches personal data.

The clause that matters most in every one of them: **how you get out.**

## 6. Tooling — what remembers for you

Issue tracker · repository and code review · CI/CD and preview environments · design source of
truth · analytics and event pipeline · error tracking · feature flags · status page · docs/wiki ·
secret manager · infrastructure as code · backup and restore tooling · on-call paging.

Tooling is not planning. But a plan nobody can find, measure or roll back is a rumour.

### The capability coverage audit

One instrument in this list is executable. `skillrouter audit` takes the area IDs you scoped from
[`MASTER.md`](MASTER.md) — or the role IDs of the people actually on the team — and returns which of
the thirteen capability domains they engage, which repositories would open each one, and which domains
have nobody accountable.

```console
$ ./bin/skillrouter audit --roles A2,C9,L1 --areas S1
**5 of 13 domains engaged, 8 uncovered.**
```

Why it is an instrument and not a dashboard: it produces a decision, not a number. An uncovered domain
is either a role you engage, a risk you accept in writing, or a scope you cut. The report names the
roles that would own the gap so the conversation has a subject; it cannot know whether the gap matters,
because that depends on the profile in [`PROFILING.md`](PROFILING.md), which only you can fill in.

---

## Named frameworks: worth it, or theatre

**Earns its place**

- **Jobs-to-be-done / job stories** — replaces personas-as-fiction with a trigger and a motivation.
- **Working Backwards (PR/FAQ)** — forces clarity about the user outcome before the build.
- **Shape Up** — appetite instead of estimates; fixed time, variable scope. Honest about cutting.
- **Pre-mortem** — cheapest risk register in existence.
- **Riskiest Assumption Test** — spend the first money on the assumption that can kill you.
- **Wardley mapping** — the best available instrument for build/buy/partner.
- **7 Powers** — the only moat framework that names mechanisms rather than vibes.
- **Kano** — separates delight from expectation, which is where feature bloat comes from.
- **Story mapping** — makes scope cuts follow the user's journey.
- **SRE error budgets** — turns "reliable enough" into a number and a trade-off.
- **DORA four keys** — the only delivery metrics with a large evidence base.
- **North Star plus a metric tree** — one number, and the arithmetic that moves it.

**Mostly theatre, in the sense usually practised**

- **TAM/SAM/SOM** with borrowed analyst numbers and no bottom-up arithmetic.
- **RICE scoring** on invented reach and confidence figures — false precision dressed as rigour.
- **40-page business plans** for a product nobody has used yet.
- **Gantt charts for discovery** — you cannot schedule a learning.
- **Personas built from demographics** rather than behaviour.
- **OKRs with thirty key results** — a to-do list with a philosophy attached.
- **Maturity models** — describe the average, prescribe nothing.
- **"Digital transformation" decks** — activity mistaken for strategy.
- **MVP used to mean "half-built"** rather than "smallest thing that tests the riskiest belief".

## What is not an instrument

- **Judgement.** Someone still has to decide which thirty of these matter for this product.
- **Taste.** Whether the copy is clear, the flow respectful, the pricing honest.
- **Organisational reality.** Who holds authority, who is protecting a position, what the founder will not hear.
- **Timing and luck.** A real input that no document can supply.
- **Feedback loops.** Planning quality is capped by how fast you learn. Every instrument above is either a way to learn faster or a way to remember what you learned.

## Minimum instrument set, two-person team

One-pager · PR/FAQ · assumption register with kill criteria · decision log · 5-user prototype
test · ERD and one state machine · threat model · pricing sheet · unit economics sheet ·
metrics spec · launch checklist · runbook · changelog.

Thirteen artefacts, roughly two days of writing, and they will outperform any checklist that is
longer than your product.
