# Discovery and assessment system

The framework is deliberately industry-neutral. This instrument supplies the context: it
determines **what kind of app is being planned**, therefore **which areas apply**, therefore
**which requirements are mandatory** — and, just as importantly, **what is still unknown**.

Three outputs, in order:

1. **An app profile** — 28 answers that classify the product.
2. **A working set** — the areas and conditional modules that are now mandatory, with the rest
   explicitly deferred.
3. **An unknown list** — requirements you cannot yet state, each with a named way to find it and
   a date by which it must be found.

Run it at kickoff, re-run it at every gate, and diff the answers. A changed answer is a
re-planning trigger.

---

## Part A — Profile questions

> For classification — complexity, assurance, purpose depth and the nearest archetype — use
> [`PROFILING.md`](PROFILING.md) and [`ARCHETYPES.md`](ARCHETYPES.md). This part establishes what
> the app *is*; profiling establishes *how demanding* it is.

Answer in writing. "Unknown" is a valid and useful answer; it becomes a row in the unknown list.

**Nature of the product**
1. What does a user get that they cannot get today, in one sentence?
2. Is this a consumer product, an internal tool, a B2B product, a marketplace, a platform others build on, or infrastructure?
3. Who is the buyer, if different from the user?
4. Who pays, and on what metric?
5. Is it used daily, weekly, seasonally, or once?

**Reach and scale**
6. Launch country or countries; languages at launch.
7. Expected users in year one, and the peak concurrent load you must survive (launch day, press, season).
8. Device and network reality of the audience: low-end Android, desktop, offline, metered data.
9. Distribution channel: public app stores, web, enterprise/private, partner or OEM, or internal deployment.

**Data and risk**
10. What personal data is collected, and is any of it sensitive (health, biometric, financial, location, children, identity documents)?
11. Does the product move money, hold funds, extend credit, or pay third parties?
12. Does it host user-generated content or enable messaging between users?
13. Does it make or inform decisions about people (eligibility, scoring, ranking, moderation, medical or financial guidance)?
14. Are any users likely to be under 18, or adults in a vulnerable position?
15. What is the worst realistic harm if the product fails or is abused?
16. What is the longest period data must be kept, and by whom is that required?

**Technology**
17. Which platforms, and does it need offline capability, real-time collaboration, push, background execution, or hardware access?
18. Which external systems must it integrate with, and which of those are identity, payment, calendar, messaging, or sector-specific?
19. Does it use AI or probabilistic models, and if so, what decision does the output influence?
20. Does it need to import or export data to be credible?
21. Is multi-tenancy, organisation hierarchy or delegated administration required?

**Commercial and organisational**
22. What is the team size and composition, and who is accountable for the product?
23. What is the budget and runway to first revenue?
24. Is there an existing brand, entity, or contract that constrains naming and terms?
25. Is any customer, investor or regulator already demanding evidence (security questionnaire, SOC 2, DPA, accessibility statement, clinical validation)?
26. What is the deadline, and what created it?

**Judgement**
27. What must be true for this to be worth doing, and what would make you stop?
28. Which three decisions here are impossible to reverse?

---

## Part B — Trigger rules

Cross-reference answers to Part A. Anything marked **mandatory** cannot be closed by silence.

| Answer pattern | Fires | Why |
| --- | --- | --- |
| Any app at all | S1–S10, P1–P9, P12, T1–T12, R1–R3, R5, R7, R9, R12, D1–D8, D10–D12, O1–O4, O6–O8, O10–O12 | The universal spine |
| Q5 = once or seasonal | D10, O5 | Activation and lifecycle differ sharply from habitual products |
| Q6 = more than one market, or any market other than your own | S9, P11, R4, O9 | Local law, payments, language, support hours |
| Q7 = launch spike or press | T7, D8, O1 | Capacity and readiness become gating |
| Q8 = low-end devices, metered data, unreliable power | P5, P7, T1, T8 | Offline, payload and degradation design |
| Q9 = app store | D7, R2, P9 | Store policy, privacy labels, accessibility expectations |
| Q10 = sensitive data | R2, R4, R11, R12 | DPIA, sector rules, insurance, evidence |
| Q11 = money movement or credit | R4, R6, R11, O5, T4 | Licensing, fraud, reconciliation, disputes |
| Q12 = UGC or messaging | P10, R6, R7, O3 | Moderation, abuse, takedown, escalation |
| Q13 = decisions about people | R7, R4, T13, R8 | Fairness, explainability, sector rules, audit trail |
| Q14 = minors or vulnerable users | R10, P9, R6 | Age assurance, safeguarding, spending limits |
| Q15 = physical, financial or psychological harm possible | R1, R6, R9, R11 | Safety engineering, incident readiness, cover |
| Q16 = statutory retention | R2, R8, O13 | Deletion promises must reconcile with law |
| Q17 = offline, real-time, hardware | T8, T1, P7 | Conflict resolution, sync, capability limits |
| Q18 = identity, payment, calendar, messaging integrations | T4, T5, D3 | Approval lead times and contract surface |
| Q19 = AI | T13, R4, R7, T12, O11 | Evals, disclosure, cost, deprecation |
| Q20 = import/export needed | T10, D10 | Portability is an activation and trust lever |
| Q21 = organisations and hierarchy | P1, T5, D7, R11 | Roles, SSO/SCIM, tenant isolation, procurement |
| Q22 = team of one to three | D1, D3, D5 | Sequencing and ownership must be deliberate |
| Q23 = under six months of runway | S5, S6, D3, D8 | Pricing and launch scope become survival decisions |
| Q24 = existing brand or entity | R3, R5, S1 | Naming, terms, IP assignment |
| Q25 = external evidence demanded | R11, R12, D12 | Certification, questionnaire pack, handover docs |
| Q26 = fixed external deadline | D3, D8 | Critical path and buffer, not scope |
| Q28 = irreversible decisions named | S10, gate G3 | They must be made before build, with ADRs |

**Rule of thumb:** if two or more conditional modules fire, they are not "extra" — they belong in
the plan's critical path, because each carries an approval, a cost or a legal exposure.

---

## Part C — The requirement discovery engine

No checklist anticipates every requirement. This is the systematic method for finding the ones
nobody told you about. Each source produces *candidate requirements*, which enter the requirement
register with a source, an obligation level (must / should / may) and a verification method.

| # | Source | Method | What it typically surfaces |
| --- | --- | --- | --- |
| 1 | **Applicable law** | Read the regulator's own guidance for your activity in each launch market; note obligations with dates | Notice content, deletion rights, age assurance, licensing, record-keeping |
| 2 | **Store policy diff** | Read the current review guidelines and Play policy end to end, then diff against last year's | New declarations, target API levels, in-app purchase rules, account deletion, testing tracks |
| 3 | **Target customer's security questionnaire** | Ask a real buyer for their vendor questionnaire, or use a public CAIQ template | SSO, audit logs, encryption detail, subprocessors, breach notification windows |
| 4 | **Insurer's proposal form** | Request a cyber or professional-indemnity quote and read the questions | MFA, backup testing, patching, incident plan — the insurer tells you what "adequate" means |
| 5 | **Accessibility conformance** | WCAG 2.2 AA checklist plus a manual assistive-tech pass | Keyboard traps, focus order, error announcements, caption gaps |
| 6 | **Threat model** | STRIDE per entry point, plus a business-logic abuse pass | Authorisation gaps, enumeration, replay, rate-limit holes, insider paths |
| 7 | **Data-flow map** | Draw every hop of personal data, including analytics, support tools and vendors | Transfers, retention gaps, shadow copies, third-party trackers |
| 8 | **Peer postmortems** | Read public incident write-ups from comparable products | Failure modes you would otherwise learn expensively |
| 9 | **Competitor review mining** | Read one-star and three-star reviews of the three closest products | Reliability, billing, support and onboarding requirements users actually care about |
| 10 | **Competitor policy pages** | Read their terms, privacy notice, status page and changelog | Obligations they accepted; features they withdrew and why |
| 11 | **Vendor contracts** | Read every DPA, SLA and API terms document | Rate limits, deprecation notice periods, data-deletion duties, audit rights |
| 12 | **Support-ticket taxonomy from an analogous product** | Borrow a taxonomy; map where your design would generate tickets | Missing self-service, unclear states, recovery gaps |
| 13 | **Procurement or tender documents** | Read a public RFP in your sector | Mandatory certifications, reporting formats, data residency |
| 14 | **Certification or audit gap assessment** | Read the control list (ISO 27001 Annex A, SOC 2 TSC) without buying the certificate | Controls you lack that a buyer will ask about |
| 15 | **Adversarial review** | Pay someone to try to break the business model, not just the software | Fraud, refund abuse, referral farming, scraping |
| 16 | **Regulatory horizon scan** | Quarterly: AI Act, Cyber Resilience Act, Data Act, accessibility law, post-quantum migration, store policy, tax rules | Obligations arriving in 6–24 months that change architecture now |

**Cadence:** 1–8 at specification; 9–14 before launch; 15 before any paid tier or UGC launch;
16 quarterly, forever.

**Obligation levels** — every discovered requirement gets one:

- **Must** — legal, contractual, safety or platform-mandated. Missing it blocks a gate.
- **Should** — required for the product to be credible to its stated users.
- **May** — desirable; goes to the backlog with everything else.

---

## Part D — Tailoring rules

The framework does not change shape; the emphasis does. These are the areas that dominate, and the
ones that can be legitimately deferred.

### By team size

| Size | Non-negotiable | Legitimately deferred |
| --- | --- | --- |
| 1–3 | S1, S2, S5, P3, P4, T2, T3, T5, R1, R2, R3, D5, D6, D8 | R11, R12 partly, O12 formally, D2 ceremony |
| 4–10 | All universal areas, plus R6 if UGC or payments | SOC 2, 24/7 support, formal change board |
| 11–40 | Plus R8, R11, O3 rota, O12, D12 handover | Nothing structural; depth increases |
| 40+ | All areas; procurement and governance become product work | — |

### By business model

- **Consumer subscription** — D9, D10, O5, P9, T12 (store commission) dominate; R3 and R11 scale with revenue.
- **Marketplace** — R6, R4, O5, P1, T4, R11; cold-start and disintermediation are the real risks.
- **B2B / enterprise** — R11, R12, P1, T5 (SSO/SCIM), R8 (audit logs), D12, R3 (MSA/DPA).
- **Internal tool** — S5 becomes cost allocation; D9 is removed; R2 and R4 shrink but never vanish; D10 and O2 dominate adoption.
- **Regulated (health, finance, children)** — R4, R10, R11, R12, T3, R8 dominate; everything else proceeds at normal weight.
- **AI-first** — T13, R4, R7, T12, O1 (drift), S10 (quality risk) dominate.
- **Hardware or embedded** — T1, T8, O6 (OTA), R9, plus conformity marking before sale.

### By platform

- **Web only** — T7, T9, D7 (SEO/indexing, not store), R1 (larger attack surface), P9.
- **Native mobile** — D7, T8, P7, O6 (OS deprecation), store economics in S5.
- **Cross-platform** — T1 trade-off recorded, plus native capability gaps.
- **API/platform** — T4, T10, R1, O7 (versioning), D11 (developer support).

### By stage

| Stage | What the framework should cost | What to skip |
| --- | --- | --- |
| Idea | 1–2 days; S1, S2, S10, G0 | Everything operational |
| Validating | 1 week; S3–S6, P1–P3, R2, G1 | Certifications, scale testing |
| Specifying | 2 weeks; P4–P12, T1–T5, R1–R3, D1–D3, G2 | Full policy suite, insurance |
| Building | Continuous; T6–T12, R5–R7, D5–D6 | Expansion planning |
| Pre-launch | 1–2 weeks; D7–D11, R9, gate G4–G5 | Anything not on the critical path |
| Operating | 1 day per month; O1–O4, O6, O8 | Re-planning the whole framework |

### What never scales down

Personal data handling, authentication and authorisation, backup and restore, incident contact
path, terms and privacy notice, accessibility of the core loop, and a named owner for each. These
seven are as necessary for a two-week internal tool as for a bank — smaller in scope, not optional
in kind.

---

## Part E — The App Profile document

Output of a completed assessment. One page, kept with the plan, diffed at every gate.

```
APP PROFILE — <name>            Version: v1     Date: <date>     Owner: <name>

Class:            <consumer / B2B / marketplace / internal / platform / infrastructure>
Promise:          <one sentence>
Primary user:     <segment>        Buyer: <segment or same>
Revenue:          <model, metric, tiers>
Markets:          <countries>      Languages: <list>
Platforms:        <web / iOS / Android / cross-platform / embedded>
Scale:            <year-one users>  Peak: <concurrency>  Devices: <baseline>
Data classes:     <public / personal / sensitive: list>
Regulated acts:   <licensing, money movement, health, minors, none>
Content:          <UGC / curated / none>
AI use:           <none / feature / core>   Decisions affected: <list>
Integrations:     <identity, payments, calendar, messaging, sector>
External evidence demanded: <SOC 2 / DPA / a11y statement / clinical / none>
Team:             <size and composition>      Runway: <months>
Deadline:         <date and why>

MANDATORY AREAS:  <IDs>
CONDITIONAL FIRED: <IDs and the trigger that fired each>
DEFERRED (with reason and review date): <IDs>
UNKNOWNS:         <n> open — see list
IRREVERSIBLE DECISIONS IDENTIFIED: <n>
```

The unknown list is the most valuable part of the exercise. Each row:

| # | Unknown | Why it matters | How we will find it | Owner | By |
| --- | --- | --- | --- | --- | --- |
| 1 | Whether a payment licence is required to hold funds for 48h | Determines whether the model is legal at launch | Written opinion from counsel; regulator Q&A | Founder | 2026-01-15 |
