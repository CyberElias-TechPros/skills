# Software profiling

The master framework is deliberately industry-neutral. Profiling is what makes it **specific**:
it classifies the software being planned, then tells you which areas deserve depth, which gates
tighten, and which obligations are structural rather than incidental.

Profiling does not add a second framework. It changes the **weighting** of the 72 areas and the
**strictness** of the seven gates.

---

## Why not a list of "app types"

A list of types is always wrong at the edges, because real products are hybrids: a fitness app with
a marketplace, a bank with a social feed, an internal tool with AI agents, a hardware device with a
subscription.

So profiling works on three levels, in this order:

1. **Axes** — 20 independent dimensions. Score these. They never lie about a hybrid.
2. **Archetypes** — 85 named presets, used only to shortcut the work and to surface known failure
   modes. A preset you do not fit is discarded, not forced.
3. **Tiers** — three scales that convert the profile into planning weight: **Complexity**,
   **Assurance**, **Purpose depth.**

The archetype name is a label. The axes are the truth.

---

## The 20 dimensions

Score each with a value and a one-line justification. Anything unknown goes on the unknown list.

| # | Dimension | Values |
| --- | --- | --- |
| 1 | **Primary job** | Inform · transact · coordinate · create · analyse · automate · monitor · entertain · teach · communicate · decide · control a physical thing |
| 2 | **User relationship** | Anonymous public · consumer · prosumer · professional tool · employee/internal · developer · machine-to-machine · multi-sided (two or more distinct user classes) |
| 3 | **Buyer** | Same as user · employer · organisation procurement · advertiser · platform · taxpayer/public funding |
| 4 | **Revenue mechanism** | Subscription · usage · transaction fee · take rate · licence · advertising · internal cost allocation · grant/public funding · none yet |
| 5 | **Harm if it fails** | Inconvenience · financial loss · legal or regulatory consequence · physical injury · loss of life · systemic/market impact |
| 6 | **Data sensitivity** | None · personal · sensitive personal · special category (health, biometric, belief, sexual, criminal) · financial · identity credentials · state/classified |
| 7 | **Money movement** | None · taking payments · holding funds · payouts to third parties · credit/underwriting · settlement/clearing |
| 8 | **User-generated content** | None · curated/professional · user content · public social graph · marketplace listings · messaging between users |
| 9 | **Decision authority** | Purely informational · recommends · decides with human review · decides autonomously with consequences for people |
| 10 | **Autonomy/AI** | Deterministic · AI-assisted (human decides) · generative content · agentic (acts on the user's behalf) · autonomous control loop |
| 11 | **Real-time requirement** | None (async) · near-real-time (seconds) · hard real-time (milliseconds) · safety interlock |
| 12 | **Connectivity** | Always-on · intermittent · offline-first · air-gapped · low-bandwidth/metered · satellite/remote |
| 13 | **Surface** | Web · native mobile · cross-platform mobile · desktop · CLI · API/headless · embedded/firmware · voice · spatial/AR/VR · wearable · in-vehicle · kiosk/signage |
| 14 | **Distribution** | Public app stores · open web · enterprise procurement · OEM/pre-install · private/internal · open source · partner marketplace |
| 15 | **Tenancy and hierarchy** | Single user · team · organisation with roles · multi-level hierarchy · reseller/white-label · public sector/multi-agency |
| 16 | **Scale shape** | Thousands of users · millions of users · machine-scale events · bursty/seasonal · steady · long tail of tiny tenants |
| 17 | **Concurrency model** | Single actor · many actors, isolated · many actors, shared state · collaborative real-time · high-frequency transactions |
| 18 | **Integration role** | Standalone · consumes others' APIs · hub others connect to · embedded SDK inside another product · infrastructure others build on |
| 19 | **Lifecycle horizon** | Campaign/ephemeral (< 1 year) · product with a roadmap (1–5 years) · long-lived platform (5–15 years) · device lifecycle (10–20 years, certified) |
| 20 | **Team and operating maturity** | Solo · small team · funded team with specialists · enterprise with formal governance |

Optional but useful: **existing obligations** — any contract, certification or regulator already
attached to the product before you start.

---

## The three scales

### Complexity (C) — how much engineering the thing genuinely requires

Complexity sets cost, team shape and which technical areas get depth. It says nothing about risk.

| Tier | Name | What it implies | Typical areas at depth |
| --- | --- | --- | --- |
| **C0** | Static | Content and forms; no persistent domain logic | P6, P9, D7 |
| **C1** | CRUD | One actor, one database, straightforward states | T3, T5, P4, D5 |
| **C2** | Workflow | Business rules, roles, notifications, integrations | T2, T4, T5, T8, D5 |
| **C3** | Integrated system | Multiple actors, money or regulated data flows, third parties, sync | T2, T3, T4, T8, T12, R1 |
| **C4** | Distributed at scale | Concurrency, consistency, latency budgets, multi-region, high volume | T7, T8, T2, T12, R9 |
| **C5** | Systems-level | Protocols, kernels, hardware, formal guarantees, decades of compatibility | T1, T2, T8, T9, O6, R9 |

**Diagnostic:** if you cannot name the three hardest technical problems, you have under-classified
by at least one tier.

### Assurance (A) — how much proof, regulation and liability the thing carries

Assurance is independent of complexity. A 400-line glucose calculator can be A4; a 400,000-line
game can be A1. This is the most commonly mis-scored dimension, and the most expensive to get wrong.

| Tier | Name | What it implies | Gate effect |
| --- | --- | --- | --- |
| **A0** | Casual | No personal data of consequence; failure is inconvenience | G4 can be self-assessed |
| **A1** | Commercial | Personal data, payments or reputation at stake | G4 needs an independent tester; privacy evidence required |
| **A2** | Trust-critical | Money movement, identity, or content that can harm; platform policy exposure | G4 external; pen test or structured assessment; incident plan rehearsed |
| **A3** | Regulated | Named regulatory regimes apply (privacy + sector + accessibility) | G4 and G5 require counsel input; evidence store mandatory |
| **A4** | Safety/legally critical | Physical harm, loss of life, statutory licensing, or market/systemic effects | External audit or certification; formal traceability from requirement to test; independent sign-off; insurance |

**Assurance tier rules of thumb**

- Personal data of any kind at scale → at least A1.
- Holding other people's money → A2 minimum, A4 if credit or settlement.
- Minors, health, or decisions about people's eligibility → A3 minimum.
- Physical actuation with a plausible injury path → A4, no exceptions.
- "We'll add compliance later" is an A-level decision made by accident.

### Purpose depth (P) — what the software is in the customer's operation

Purpose depth predicts retention, support load and how much of the product is data versus interface.

| Tier | Name | The software is… | Consequence for planning |
| --- | --- | --- | --- |
| **P1** | Presence | A brochure, a landing page, a directory listing | D7 and P9 dominate; almost nothing else |
| **P2** | Tool | Something one person uses to do a task faster | Activation and craft dominate; T-light |
| **P3** | Workflow | The path work takes between people and systems | States, notifications, permissions, integrations |
| **P4** | System of record | The authoritative source of a fact people rely on | Data model, export, retention, migration dominate |
| **P5** | System of action | Where transactions or decisions are executed | Correctness, audit trail, reconciliation, incident response |
| **P6** | System of intelligence | Where recommendations or judgements are produced | Evals, explainability, drift, fairness, model governance |
| **P7** | Platform | Something others build on | API contracts, deprecation, developer support, economics of the ecosystem |

**Diagnostic:** ask what happens if the product is switched off for a week. If the answer is "nothing
much", it is P1 or P2. If it is "the business stops", it is P5 or higher — and support, backups and
incident response must be planned accordingly, regardless of how simple the code is.

---

## How profile becomes planning weight

### Weights by complexity

| Tier | Layers at depth | Areas that can be light |
| --- | --- | --- |
| C0 | 2 (experience), 5 (launch) | T2–T13 mostly, O1–O3, R1 partly |
| C1 | 2, 3 (data + identity), 5 | T7–T13, O10–O13 |
| C2 | 2, 3, 4 (authz, privacy), 5 | T7, T12, O10 |
| C3 | 2, 3, 4, 5 | None in layers 3–5; layer 1 can be brief |
| C4 | 3, 4, 6 dominate | Layer 1 is a page, not a project |
| C5 | 3, 4, 6 dominate; 6 is permanent | Same — with a formal change process |

### Weights by assurance

| Tier | Areas raised to mandatory depth | Gate additions |
| --- | --- | --- |
| A0 | R2 (basic), R5 | None |
| A1 | R1, R2, R3, R9, O1 | Independent test at G4 |
| A2 | R1, R2, R6, R8, R9, R11, O3, O5 | External pen test; incident drill; reconciliation evidence |
| A3 | R1–R4, R8, R9, R11, R12, plus sector module | Counsel sign-off; evidence store; formal DPIA |
| A4 | R1–R12 all, T8, T9, O3, O13 | Independent audit; traceability matrix; certification or equivalent; insurance |

### Weights by purpose depth

| Tier | Areas that carry the product | Underweight at your peril |
| --- | --- | --- |
| P1 | D7, P9, P8 | Analytics (P12) — you cannot improve a page you cannot measure |
| P2 | D10, P7, P8, P12 | Retention (O4) — tools are abandoned silently |
| P3 | P4, P7, T4, O2 | Support (D11) — workflow failures surface as tickets |
| P4 | T3, T10, R8, O10 | Export (T10) — record systems are judged by their exits |
| P5 | R1, R8, R9, O5, T8 | Incident response (O3) — money does not wait for office hours |
| P6 | T13, R7, R8, O1 | Evaluation (T13) — unmeasured models drift without alarm |
| P7 | T4, T10, O7, D11 | Deprecation (T4) — platforms die of breaking changes |

---

## The profiling procedure

**Step 1 — Score the axes (60–90 minutes).** Twenty dimensions, values plus a one-line reason.
Do this with the person who holds the product vision and someone technical in the same room.

**Step 2 — Find the nearest archetypes (15 minutes).** Open `ARCHETYPES.md`, pick one to three.
Read their *classic failure* line: if it describes your plan, you have found something useful.
Note any archetype obligation you had not considered.

**Step 3 — Set the tiers (15 minutes).** Complexity, assurance, purpose. Write one sentence of
justification for each — the justification is what you will re-read when the numbers are
inconvenient.

**Step 4 — Derive the working set.** Start from the universal spine in `ASSESSMENT.md`, add the
areas the tiers raised, remove nothing without recording it as a decision. The output is a list of
areas with a depth label: *deep*, *normal*, *light*.

**Step 5 — Check the gate implications.** Assurance tier sets G4/G5 strictness. Record which
evidence becomes mandatory and who signs.

**Step 6 — Re-profile at every gate and after any change to axes 5–10** (harm, data, money, content,
decision authority, autonomy). Those six move assurance, and assurance is the expensive axis.

---

## Profiling card

One page. Lives with the App Profile from `ASSESSMENT.md` and is diffed at every gate.

```
PROFILE CARD — <name>                          v1 · <date> · <owner>

AXES
 1 Primary job        <value> — <why>
 2 User relationship  <value> — <why>
 3 Buyer              <value>
 4 Revenue            <value>
 5 Harm if fails      <value>
 6 Data sensitivity   <value>
 7 Money movement     <value>
 8 User content       <value>
 9 Decision authority <value>
10 Autonomy/AI        <value>
11 Real-time          <value>
12 Connectivity       <value>
13 Surface            <value>
14 Distribution       <value>
15 Tenancy            <value>
16 Scale shape        <value>
17 Concurrency        <value>
18 Integration role   <value>
19 Lifecycle horizon  <value>
20 Team maturity      <value>

ARCHETYPES   <nearest 1–3>
TIERS        Complexity C<0–5> · Assurance A<0–4> · Purpose P<1–7>
JUSTIFICATION <one sentence per tier>

WORKING SET
 Deep areas    <IDs — expect 12–20>
 Normal areas  <IDs>
 Light areas   <IDs — with the reason>
 Fired modules <conditional areas, from ASSESSMENT Part B>

GATE EFFECT   G4: <what becomes mandatory>   G5: <who signs>
UNKNOWNS      <n> — see list
```

---

## Worked examples

**A habit-tracking app for consumers**
Job: coordinate (personal) · consumer · subscription · harm: inconvenience · personal data only ·
no money movement · no UGC · informational · deterministic · offline-tolerant · mobile ·
public stores · single user · thousands · single actor · standalone · product horizon · solo team.
→ **C1 · A1 · P2.** Deep: P7–P9, P12, D10, R2, D7, O4. Light: T7–T13, O10–O13. The failure mode
is silent abandonment, not downtime — so instrumentation and retention design outrank architecture.

**A telehealth service with prescribing**
Job: transact (care) · consumer + clinician · insurance/self-pay · harm: physical · special-category
data · payments · no public UGC · recommends/decides with review · assistive AI possible ·
near-real-time · always-on · mobile + web · stores + web · multi-role · thousands–millions ·
shared state · consumes + hub · platform horizon · small team.
→ **C4 · A4 · P5.** Deep: R2–R4, R8, R9, T5, T8, O3, O5. Counsel and clinical governance from
day one; traceability from requirement to test; incident and breach notification rehearsed.

**A two-sided marketplace for home services**
Job: coordinate + transact · two user classes · take rate · harm: financial + physical (at a
customer's home) · personal + payment data · payments and payouts · listings and reviews ·
recommends · deterministic · near-real-time · always-on · mobile · stores · multi-tenant by
provider · millions · shared state · hub · product horizon · small team.
→ **C4 · A3 · P5.** Deep: R6, R4, O5, P1, T4, T8, R8, O3. The hard problems are liquidity, trust
and payouts — not the app. Vet suppliers, reconcile money, and plan for disputes before launch.

**An internal operations dashboard**
Job: analyse · employee · internal cost · harm: inconvenience/financial · internal data · no
money movement · no UGC · informational · deterministic · async · always-on · web · private ·
organisation roles · hundreds · single actor · consumes APIs · product horizon · small team.
→ **C2 · A1 · P3.** Deep: T5, R8, P1, P12, O1. Skip store work entirely; invest in permissions and
access logs, because internal tools are the most over-privileged software in most companies.

**An agentic assistant that acts on the user's behalf**
Job: automate · consumer or professional · subscription · harm: financial + reputational · personal
+ credentials · can move money if given tools · no UGC · decides autonomously within limits ·
agentic · async · always-on · web/mobile · stores + web · single user or team · millions ·
shared state · hub · product horizon · small team.
→ **C4 · A3 · P6.** Deep: T13, R1, T5, R2, R7, R8, T12, O1. The novel requirement is **bounded
authority**: every action needs a scope, a confirmation boundary, an undo path and an audit trail.

---

## Profiling hybrids

When a product spans archetypes, do not average the tiers — **take the maximum on assurance and
the maximum on complexity**, then write down which parts of the product carry that maximum.

- A habit app with a paid coaching marketplace is C3/A3 for the marketplace slice only. Label the
  slices separately, and let each slice carry its own evidence.
- A clinical tool with a marketing site is A4 for the clinical surface, A1 for the site. One
  repository, two profiles.
- A consumer app with an AI agent that can spend money is A3 for the agent path even if the rest is
  A1. The agent's authority, not the app's category, sets the tier.

**Rule:** profile the riskiest *slice*, not the average product. Averages hide the one path that
can hurt someone.

---

## What profiling cannot tell you

It cannot tell you whether the product should exist (that is S1–S4), whether anyone will pay
(S5–S6), or whether your specific team can build it (S7). It tells you **what kind of thing you are
building**, so the rest of the framework can be weighted honestly instead of uniformly.
