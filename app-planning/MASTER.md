# App Planning Master System — the master framework

Seventy-two planning areas across six layers. Every area carries the same nine fields, so the
framework can be walked the same way whether you are planning a two-week utility or a regulated
platform.

**Reading rules**

- `U` — **universal**. Every app must decide this area, even when the decision is "not
  applicable, because…". An undecided universal area is a gate failure.
- `C` — **conditional**. Apply when the named trigger fires. `ASSESSMENT.md` decides which fire.
  "Not applicable" is only valid when it names the trigger that did not fire.
- Area IDs are **stable**. Gates, registers, checklists and templates reference them. Do not
  renumber.
- An area is **closed** only when its *Acceptance* condition is evidenced in a register — a
  paragraph in a document is not evidence an auditor or a new hire could use.

**The nine fields**

| Field | Question it forces |
| --- | --- |
| Purpose | What must be decided, and why does it matter? |
| Requirement | What must the app do or guarantee? |
| Options | What approaches exist, and what is the trade-off? |
| Depends on | Which other decisions or systems constrain this one? |
| Risks | What could fail, cause harm, or cost more than expected? |
| Owner | Who decides, who implements, who maintains? |
| Evidence | How will we know the decision is sound? |
| Acceptance | What measurable condition means "done"? |
| Lifecycle | What must be reviewed, changed or retired later? |

**Layer map**

| Layer | Areas | Question |
| --- | --- | --- |
| 1 Strategy and viability | S1–S10 | Should this exist, for whom, and can it pay for itself? |
| 2 Product definition and experience | P1–P12 | What exactly does it do, and how does a person move through it? |
| 3 Technical and data architecture | T1–T13 | How does it work, and what does it cost to run? |
| 4 Trust, risk and governance | R1–R12 | What could go wrong, who is accountable, what is the law? |
| 5 Delivery and market launch | D1–D12 | Who builds it, how is quality proven, how does it reach people? |
| 6 Operations and evolution | O1–O13 | How does it stay alive, improve, and eventually stop? |

---

## Layer 1 — Strategy and viability

### S1 · Concept, promise and pitch · `U`

- **Purpose** — Decide what this is in one sentence a stranger can repeat, and what it refuses to be.
- **Requirement** — One promise binding user, outcome and mechanism; at least three explicit non-goals.
- **Options** — New category · displacement of an incumbent · narrow wedge into a big market · infrastructure others build on. Each implies different pricing, messaging and sales motion.
- **Depends on** — S2, S3, S4.
- **Risks** — A promise so broad it cannot fail or be tested; a concept that is really a feature list.
- **Owner** — Founder or sponsor.
- **Evidence** — Five strangers repeat the promise back correctly; three target users recognise their problem in it.
- **Acceptance** — A one-page brief exists, including non-goals, and everyone who will build it has read it.
- **Lifecycle** — Re-read at every gate. Changing the promise is a re-plan, not a rebrand.

### S2 · Problem evidence and current alternatives · `U`

- **Purpose** — Establish that the problem is real, frequent and expensive, and what people do instead today.
- **Requirement** — Documented evidence of behaviour, not enthusiasm; the cost of the status quo in money, time, risk or embarrassment.
- **Options** — Interviews · observation/shadowing · support-forum mining · spend analysis · search-demand data · competitor review mining. Triangulate at least two.
- **Depends on** — Access to real users.
- **Risks** — Solving a problem people admire but will not act on; sample bias; polite answers.
- **Owner** — Product with founder.
- **Evidence** — 8–15 problem interviews with themes counted, plus one artefact showing current workaround cost.
- **Acceptance** — Themes table with frequencies, the top three alternatives named, and one quantified cost of the status quo.
- **Lifecycle** — Re-test annually or when entering a new segment.

### S3 · Market, segments and demand · `U`

- **Purpose** — Decide which segment you serve first, and prove demand exists there now.
- **Requirement** — Bottom-up sizing (units × price × reachable share), segment chosen for reachability and willingness to pay, demand signals listed.
- **Options** — Narrow high-value segment first · broad low-price volume · geographic beachhead · channel-led entry through a partner.
- **Depends on** — S2, S4, S9.
- **Risks** — Borrowed TAM figures; a segment too dispersed or too poor to serve profitably; demand that exists but is unmonetisable.
- **Owner** — Founder with growth.
- **Evidence** — Arithmetic shown, not asserted; at least two independent demand signals.
- **Acceptance** — A one-page sizing model with named assumptions, and a segment definition that excludes people.
- **Lifecycle** — Revisit at each pricing or geography change.

### S4 · Competition, substitutes and defensibility · `U`

- **Purpose** — Understand what you are actually up against, and name the mechanism that keeps you alive.
- **Requirement** — Three to five named competitors plus the real substitutes (spreadsheet, WhatsApp group, intern, nothing); one defensibility mechanism stated plainly.
- **Options** — Switching costs · network effects · scale economics · counter-positioning · cornered resource · process power · brand. Pick one primary, one secondary.
- **Depends on** — S1, S3.
- **Risks** — Feature-parity war with a better-funded competitor; a platform absorbing you as a free feature; a moat that is really a head start.
- **Owner** — Founder.
- **Evidence** — Teardown artefacts (screenshots, pricing, onboarding), plus a written answer to "what happens when the incumbent copies this".
- **Acceptance** — Competitor matrix and a moat statement no more than two sentences long.
- **Lifecycle** — Review quarterly; competitive shifts are leading indicators of churn.

### S5 · Business model, pricing and packaging · `U`

- **Purpose** — Decide who pays, for what, and on which metric — the single most reversible-expensive commercial choice.
- **Requirement** — Revenue model, pricing metric, packaging tiers, the purpose of any free tier, discount policy, and the value metric the price tracks.
- **Options** — Per seat · per usage · per outcome · flat subscription · transaction fee · advertising · licensing · internal cost allocation (for tools with no market).
- **Depends on** — S3, S6, R3.
- **Risks** — A metric misaligned with value (users punished for using it); a free tier that subsidises power users; pricing that cannot be raised later.
- **Owner** — Founder with finance.
- **Evidence** — Willingness-to-pay signal (pre-order, deposit, paid pilot, priced waitlist) and price sensitivity from at least one real conversation per tier.
- **Acceptance** — Pricing sheet with metric, tiers, gates, discount rules and a documented rationale.
- **Lifecycle** — Review every two quarters; grandfathering rules written before the first increase.

### S6 · Unit economics, funding and runway · `U`

- **Purpose** — Know what a user costs to serve, what they are worth, and how long the money lasts.
- **Requirement** — Cost per active user (infrastructure + AI + support + payment fees), contribution margin, CAC ceiling, payback period, runway in months, three scenarios.
- **Options** — Bootstrap · revenue-funded · grant or competition funding · equity · debt · internal budget allocation.
- **Depends on** — S5, T12.
- **Risks** — Costs that scale faster than revenue (AI tokens, storage, support); FX exposure; payout lag strangling cash; a model that only works at a scale you cannot reach.
- **Owner** — Founder with finance.
- **Evidence** — A model where every input is a named assumption with a source; a break-even calculation that survives a 30% cost increase.
- **Acceptance** — Three-scenario model, break-even units, and a written action to take at month N if revenue has not arrived.
- **Lifecycle** — Monthly update; re-underwrite at each funding or pricing event.

### S7 · Feasibility, capability and build/buy/partner · `U`

- **Purpose** — Establish that you can actually build and run this with the people and partners you have.
- **Requirement** — Capability map with build/buy/partner per component, skills gaps named, external approvals identified with realistic lead times.
- **Options** — Build for differentiation only · buy commodity · partner for distribution or compliance · outsource non-core — with an explicit reason per choice.
- **Depends on** — T2, T13, D3.
- **Risks** — Bespoke builds of commodity problems; one API provider with no fallback; approvals (store review, OAuth verification, payments KYB, sector licensing) discovered late on the critical path.
- **Owner** — Technical lead with founder.
- **Evidence** — A timeboxed spike for the riskiest unknown; written quotes or contracts for bought components; approval timelines confirmed from the provider, not guessed.
- **Acceptance** — Capability table with a decision per row and named approval lead times in the plan.
- **Lifecycle** — Re-check annually and at every major platform change.

### S8 · Goals, success metrics and strategic thesis · `U`

- **Purpose** — Define what "working" means before you are emotionally invested in it.
- **Requirement** — One north-star metric, a metric tree that explains how it moves, three decision metrics that determine continuation, and the strategic thesis in one paragraph.
- **Options** — North-star tree · OKRs · KPI dashboard · explicit stage thresholds. Choose one and keep it for at least two quarters.
- **Depends on** — P12, O4.
- **Risks** — Vanity metrics; goals that move after the fact; more metrics than decisions.
- **Owner** — Founder or product lead.
- **Evidence** — Baseline values captured before launch; definitions precise enough that two people compute the same number.
- **Acceptance** — Metrics spec with formulas, sources and owners; a written kill/pivot threshold.
- **Lifecycle** — Quarterly review; definitions are versioned, not quietly changed.

### S9 · Geography, sequencing and expansion · `U`

- **Purpose** — Choose where to launch and in what order, with the local realities that determine feasibility.
- **Requirement** — Launch market choice with reasons (payment rails, device mix, language, regulation, competition, cost of support), and an expansion sequence with entry criteria.
- **Options** — Single market until profitable · regional cluster · English-first global · regulated-market-last.
- **Depends on** — S3, R4, P11, O9.
- **Risks** — Launching everywhere at once; compliance per country discovered late; a market with no local payment method or support hours.
- **Owner** — Founder.
- **Evidence** — A per-market checklist covering payments, tax, language, data transfer, store presence and support coverage.
- **Acceptance** — Launch market named with five supporting facts; expansion order written with gates.
- **Lifecycle** — Revisit annually and before each new market.

### S10 · Assumptions, risks and the validation plan · `U`

- **Purpose** — Make the things you are guessing explicit, ranked by what happens if you are wrong.
- **Requirement** — Assumption register with test, cost, deadline and kill criterion; risk register with owner and trigger; pre-mortem.
- **Options** — Riskiest-assumption-first testing · parallel small tests · sequential gated learning.
- **Depends on** — Everything above; feeds every gate.
- **Risks** — Confirmation research; assumptions that never get tested because the build starts first; risks with no owner.
- **Owner** — Founder; each row has an individual owner.
- **Evidence** — Every P0 assumption has a test that costs less than the decision it informs.
- **Acceptance** — Top ten assumptions ranked, each with a dated test and a written kill criterion.
- **Lifecycle** — Reviewed at every gate; closed rows keep their result, not just a tick.

---

## Layer 2 — Product definition and experience

### P1 · Users, roles, permissions and exclusions · `U`

- **Purpose** — Define precisely who the product is for, who may do what, and who it is not for.
- **Requirement** — Primary and secondary segments, excluded groups, buyer versus user, role × permission matrix.
- **Options** — Single role · two-role (user/admin) · multi-role with delegation · organisation with seats and sub-roles.
- **Depends on** — S3, T5.
- **Risks** — Designing for everyone; permission model that needs rebuilding when organisations arrive; confusing the payer with the user.
- **Owner** — Product.
- **Evidence** — Role matrix reviewed against real workflows; at least five users able to describe their role in the product's words.
- **Acceptance** — One-page role matrix and a named excluded group.
- **Lifecycle** — Revisit whenever a new segment or enterprise customer appears.

### P2 · Jobs, journeys and the core loop · `U`

- **Purpose** — Model the trigger, the job and the return visit, so the product has a loop rather than a funnel.
- **Requirement** — Job stories with trigger and motivation; end-to-end journey from first hearing about the app to habitual use; the aha moment named.
- **Options** — Single-player tool loop · social loop · two-sided loop · periodic-use tool · event-driven notification loop.
- **Depends on** — P1, S2.
- **Risks** — Optimising acquisition before a retention loop exists; a journey that assumes the user already cares.
- **Owner** — Product with design.
- **Evidence** — Journey map validated with five users; the aha moment reproduced in a prototype test.
- **Acceptance** — Journey map with entry points, decision points, drop-off risks and the loop's return trigger.
- **Lifecycle** — Revisit when activation or retention falls below target.

### P3 · Scope, MVP and release slicing · `U`

- **Purpose** — Decide the smallest complete loop that proves the value, and what waits.
- **Requirement** — Full feature inventory tagged MVP / next / later / never; the invisible 30% included (signup, billing, admin, legal pages, export, deletion, notifications, error pages).
- **Options** — Vertical slice · horizontal platform first · concierge MVP (manual behind the curtain) · single-segment launch.
- **Depends on** — P2, P4, S5.
- **Risks** — "MVP" that is a half-product nobody can use; invisible requirements discovered at launch; scope by loudest voice.
- **Owner** — Product.
- **Evidence** — Every MVP item traced to a job story it serves; estimate for the invisible 30% explicit.
- **Acceptance** — Inventory with tags, MVP defined as a usable end-to-end loop, and a written won't-have list.
- **Lifecycle** — Re-baselined at each release; changes require the change-control rule in P4.

### P4 · Functional requirements and acceptance criteria · `U`

- **Purpose** — Turn intent into statements a developer can build and a tester can falsify.
- **Requirement** — Given/When/Then acceptance criteria per story; state machines for every lifecycle; traceability from requirement to test.
- **Options** — User stories · job stories · use cases · formal SRS (where contract or regulation demands it).
- **Depends on** — P3, T3.
- **Risks** — Unspecified states causing "impossible" bugs; requirements that cannot be verified; scope drift without a change rule.
- **Owner** — Product with engineering.
- **Evidence** — Each requirement passes four tests: unambiguous, verifiable, feasible, traceable.
- **Acceptance** — Every MVP requirement has criteria and a linked test; every lifecycle has a state diagram.
- **Lifecycle** — Requirements are versioned; retired requirements are marked, not deleted.

### P5 · Non-functional requirements · `U`

- **Purpose** — Specify the qualities that decide whether the product is usable in the real world.
- **Requirement** — Numbers for latency (p50/p95), availability, RPO/RTO, concurrency, max payload, cost per request, supported devices/OS, offline tolerance, accessibility level.
- **Options** — Target-and-measure per attribute · differentiated targets per tier (free vs paid) · explicit degradation rules.
- **Depends on** — T7, T8, P9, S6.
- **Risks** — Adjectives ("fast", "secure", "scalable") that cannot be tested; targets set without a cost.
- **Owner** — Technical lead.
- **Evidence** — Each NFR tied to a measurement method and a dashboard.
- **Acceptance** — Table of NFRs with target, measurement, current value and owner.
- **Lifecycle** — Reviewed quarterly and before any pricing tier change.

### P6 · Information architecture, navigation and screen inventory · `U`

- **Purpose** — Make everything reachable, and know how many screens the product actually has.
- **Requirement** — Screen inventory, navigation model, entry points (deep link, notification, search, share), back behaviour, URL structure if web.
- **Options** — Tabs · drawer · stack · hub-and-spoke · search-first; different on mobile and desktop.
- **Depends on** — P1, P2.
- **Risks** — Orphan screens; deep links that land nowhere; navigation that grows one item per feature.
- **Owner** — Design with product.
- **Evidence** — Clickable prototype walked end to end by someone unfamiliar with the product.
- **Acceptance** — Screen inventory complete with entry points and states; every deep link resolves.
- **Lifecycle** — Revisit each release; prune rather than accumulate.

### P7 · Interaction, states and content design · `U`

- **Purpose** — Design the moments users actually meet: waiting, failing, emptiness and recovery.
- **Requirement** — Every screen has loading, empty, partial, error, offline, permission-denied, rate-limited and success states; microcopy written, not lorem.
- **Options** — Skeleton screens · optimistic UI · explicit retry · offline queue with status · progressive disclosure.
- **Depends on** — P6, T8.
- **Risks** — Happy-path-only design; error messages that blame the user; silence where feedback is needed.
- **Owner** — Design with engineering.
- **Evidence** — State inventory per screen; usability test includes at least one failure path.
- **Acceptance** — No screen ships with an undesigned state; copy reviewed for plain language.
- **Lifecycle** — Update with each new failure mode discovered in support or incidents.

### P8 · Visual design and design system · `U`

- **Purpose** — Make the product legible, consistent and fast to build, without building a design system larger than the product.
- **Requirement** — Type scale, colour with contrast ratios, spacing, 8–15 components with all states, icon set, imagery rules, dark-mode decision.
- **Options** — Platform-native (HIG/Material) · custom brand system · headless component library · tokens only.
- **Depends on** — P9, S1.
- **Risks** — Design system becomes the project; inconsistent components doubling build time; brand applied over usability.
- **Owner** — Design.
- **Evidence** — Components in code match design source; contrast checked numerically.
- **Acceptance** — Token file and component inventory exist in the repository, with states.
- **Lifecycle** — Versioned with the product; deprecated components removed.

### P9 · Accessibility and inclusive design · `U`

- **Purpose** — Make the product usable by people with disabilities, low literacy, low-end devices and poor connectivity — and meet the law where it applies.
- **Requirement** — WCAG 2.2 AA target, keyboard and focus, screen-reader labels, contrast, touch targets, text scaling, reduced motion, captions, plain language, accessible errors and forms.
- **Options** — Retrofit audit · build-in from components · third-party overlay (does not achieve conformance).
- **Depends on** — P8, P7, R4.
- **Risks** — Retrofit costing three times the original build; legal exposure (European Accessibility Act and equivalents); exclusion of the users who need it most.
- **Owner** — Design with engineering; accessibility champion named.
- **Evidence** — Automated scan, manual keyboard and screen-reader pass, and testing by at least one assistive-technology user.
- **Acceptance** — Documented conformance level, published accessibility statement, and no critical failures on the core loop.
- **Lifecycle** — Tested each release; statement reviewed annually.

### P10 · Content, moderation and editorial · `C` *(trigger: user-generated or curated content, or any public-facing claims)*

- **Purpose** — Decide who creates, approves, corrects and removes content — and how harm is handled.
- **Requirement** — Content types and owners, editorial standards, review workflow, reporting and appeals, moderation tools, escalation, corrections policy, rights/licence for user content.
- **Options** — Pre-moderation · post-moderation with reporting · community moderation · automated detection plus human review · no UGC (remove the feature).
- **Depends on** — R6, R7, P1.
- **Risks** — Harm to users and to brand; moderator burnout; inconsistent enforcement; regulated-speech obligations (DSA notice-and-action).
- **Owner** — Content or community lead.
- **Evidence** — Policy documents, moderation queue with SLAs, and a sampled review of decisions for consistency.
- **Acceptance** — Published policy, working reporting flow, appeal route, and named on-call for abuse spikes.
- **Lifecycle** — Policy reviewed quarterly; tools re-evaluated as volume grows.

### P11 · Localisation, internationalisation and regional behaviour · `C` *(trigger: more than one locale, or a single non-English market)*

- **Purpose** — Make the product behave correctly for the people, currency and calendar of each market.
- **Requirement** — Locale formats (dates, numbers, currency, names, addresses, phone), time zones and DST, calendars, RTL and text expansion, translation workflow and QA, market-specific payments and pricing.
- **Options** — English-only with locale-aware formatting · full translation · market-specific builds.
- **Depends on** — P7, S9, O9.
- **Risks** — Translated but not localised; strings hard-coded; DST bugs in scheduling; price mismatch across stores.
- **Owner** — Product with localisation vendor or in-market reviewer.
- **Evidence** — Pseudo-localisation test and a native-speaker review of the core loop.
- **Acceptance** — Locale list, formats table, translation source of truth, and a smoke test per locale.
- **Lifecycle** — New strings ship with translation keys from day one; locale list reviewed annually.

### P12 · Analytics and instrumentation · `U`

- **Purpose** — Ensure the questions you will ask after launch can be answered, with definitions everyone agrees on.
- **Requirement** — Event taxonomy, metric definitions and formulas, identity stitching, consent-aware collection, funnel and cohort design, data-quality checks.
- **Options** — Product analytics vendor · warehouse-first with event pipeline · server-side only · minimal (privacy-first) measurement.
- **Depends on** — S8, R2, O4.
- **Risks** — Cannot reconstruct the funnel later; inconsistent event names; inflated numbers from bots or double-counting; tracking that breaches consent.
- **Owner** — Product with data.
- **Evidence** — Events validated in staging against expected counts; one dashboard built before launch.
- **Acceptance** — Naming convention, definitions doc, and verified events for every step of the core loop.
- **Lifecycle** — Taxonomy versioned; deprecated events marked; quarterly audit for drift.

---

## Layer 3 — Technical and data architecture

### T1 · Platform and distribution strategy · `U`

- **Purpose** — Choose where the product lives, knowing exactly what each option costs you.
- **Requirement** — Platform decision with trade-offs recorded: distribution reach, install friction, push, offline, background execution, store billing, update control, native capabilities.
- **Options** — Web/PWA · native iOS · native Android · cross-platform framework · desktop · embedded/OEM · API-only.
- **Depends on** — S9, P5, D7.
- **Risks** — Two codebases and one small team; dependence on store policy and commission; web-only where the audience is app-native (or the reverse).
- **Owner** — Technical lead with product.
- **Evidence** — Device and channel data for the target market; spike of the riskiest platform capability.
- **Acceptance** — Written decision with rejected options and the condition that would reverse it.
- **Lifecycle** — Revisited at major OS or policy changes; recorded as a decision in the register.

### T2 · System architecture and boundaries · `U`

- **Purpose** — Draw the system so that boundaries, failure domains and ownership are obvious.
- **Requirement** — Context, container and component views; synchronous versus asynchronous paths; tenancy model; single points of failure; where state lives.
- **Options** — Modular monolith · service-oriented · serverless · event-driven · BFF per client.
- **Depends on** — T3, T4, T7.
- **Risks** — Distributed monolith; premature microservices; shared database across services; unclear ownership of data.
- **Owner** — Technical lead.
- **Evidence** — Diagram reviewed by someone outside the team; each boundary justified by a change or failure reason.
- **Acceptance** — Architecture description with decisions and rejected alternatives (ADR-linked).
- **Lifecycle** — Reviewed each quarter; architecture debt recorded like code debt.

### T3 · Data model, ownership, and lifecycle · `U`

- **Purpose** — Define what is stored, who owns each field, how it changes and how it dies.
- **Requirement** — Entities, keys, relationships, ownership and access rules; retention per type; deletion propagation to backups, logs, analytics and processors; migration strategy.
- **Options** — Relational · document · key-value · event log · hybrid; single- versus multi-tenant schema.
- **Depends on** — R2, T8.
- **Risks** — Irreversible schema choices; orphaned personal data; deletion that misses replicas; migration without rollback.
- **Owner** — Technical lead with data.
- **Evidence** — ERD plus data dictionary; a deletion test traced through every store.
- **Acceptance** — Data dictionary with classification and retention per field, and a rehearsed migration path.
- **Lifecycle** — Schema changes versioned; retention reviewed annually with legal.

### T4 · API and integration contracts · `U`

- **Purpose** — Make every boundary explicit enough that neither side breaks silently.
- **Requirement** — Style (REST/GraphQL/gRPC/events/webhooks), versioning, pagination, idempotency, error format (RFC 9457), rate limits, auth, signing, retries, deprecation notice.
- **Options** — Contract-first (OpenAPI/AsyncAPI) · code-first with generated docs · internal-only RPC · event streaming.
- **Depends on** — T2, T5, T11.
- **Risks** — Breaking changes discovered by customers; retry storms; webhook replay; unbounded payloads.
- **Owner** — Engineering.
- **Evidence** — Contract tests in CI; a sandbox consumers can use.
- **Acceptance** — Published contract, versioning policy, and a deprecation window in writing.
- **Lifecycle** — Versioned; breaking changes announced on a defined schedule.

### T5 · Identity, authentication and authorisation · `U`

- **Purpose** — Get the hardest, most breached part of any app right: who you are and what you may touch.
- **Requirement** — Auth methods (passkeys/WebAuthn, OAuth/OIDC, email magic link, SAML/SCIM for organisations), session management, MFA, recovery, role model, object-level authorisation, tenant isolation, audit of privileged actions.
- **Options** — Managed identity provider · self-built · social login only · enterprise SSO add-on.
- **Depends on** — P1, R1, R2.
- **Risks** — Authorisation bugs (the most common serious breach class); account takeover; unrecoverable 2FA; session fixation; over-broad admin tokens.
- **Owner** — Engineering with security.
- **Evidence** — Authorisation tests per role and per object; recovery path rehearsed; abuse cases tested.
- **Acceptance** — Tested permission matrix, MFA available, recovery documented, and privileged actions logged.
- **Lifecycle** — Reviewed annually and after any incident; credential and token lifetimes defined.

### T6 · Infrastructure, environments and deployment · `U`

- **Purpose** — Make shipping routine, reversible and reproducible.
- **Requirement** — Hosting model, infrastructure as code, CI/CD, preview environments, secrets management, configuration per environment, migration execution, rollback, backups.
- **Options** — Managed platform · containers · serverless · single VM (acceptable at small scale, dangerous as a habit) · on-premise where mandated.
- **Depends on** — T2, T7, D6.
- **Risks** — Snowflake production; secrets in the client or in git; unrehearsed rollback; environments that drift.
- **Owner** — Engineering.
- **Evidence** — A deploy from clean repo to staging with no manual steps; a rollback performed as a drill.
- **Acceptance** — Documented pipeline, IaC coverage, secrets in a manager, and both deploy and rollback rehearsed.
- **Lifecycle** — Updated with platform changes; credentials rotated on a schedule.

### T7 · Performance, scalability and capacity · `U`

- **Purpose** — Set budgets and know what breaks first when usage multiplies.
- **Requirement** — Latency budget per interaction, payload and bundle budgets, caching strategy, queue and backpressure design, load test at 3–5× expected peak, bottleneck list.
- **Options** — Vertical scaling · horizontal scaling · read replicas · aggressive caching · async offload · CDN at the edge.
- **Depends on** — P5, T6, T12.
- **Risks** — Launch or press spike; N+1 queries surfacing only at volume; cache stampede; cost blowout from scaling badly.
- **Owner** — Engineering.
- **Evidence** — Load test results with the failure point identified; production p95 tracked against budget.
- **Acceptance** — Documented budget, one load test at target multiple, and a ranked list of the first three bottlenecks.
- **Lifecycle** — Re-tested before each major launch and after any architectural change.

### T8 · Reliability, offline behaviour and resilience · `U`

- **Purpose** — Decide how the product behaves when the network, a provider or a device fails — because they will.
- **Requirement** — SLOs, graceful degradation, retries with backoff and jitter, timeouts, circuit breakers, idempotency, offline queue and conflict resolution, resumable uploads.
- **Options** — Optimistic with reconciliation · pessimistic with blocking · offline-first with CRDTs or last-write-wins · read-only degraded mode.
- **Depends on** — T3, T7, P5.
- **Risks** — Data loss on conflict; duplicate writes; thundering herd on recovery; silent staleness.
- **Owner** — Engineering.
- **Evidence** — Failure drills: dependency killed, token expired, network dropped mid-write, clock skewed.
- **Acceptance** — SLOs published, failure behaviour documented per dependency, and one drill performed and timed.
- **Lifecycle** — Drills each quarter; SLOs reviewed monthly against error budget.

### T9 · Build, supply chain and dependency integrity · `U`

- **Purpose** — Know what is in your software and be able to prove it.
- **Requirement** — Dependency pinning, SBOM generation, signed artefacts and provenance, licence scanning, secret scanning, vulnerability scanning, update policy, third-party SDK review.
- **Options** — Managed build service · self-hosted CI · reproducibility via containers · vendor attestations (SLSA levels).
- **Depends on** — T6, R1, R5.
- **Risks** — Compromised dependency or build pipeline; copyleft contamination; unpatched transitive libraries; regulatory obligations (EU Cyber Resilience Act, SBOM expectations from buyers).
- **Owner** — Engineering with security.
- **Evidence** — SBOM produced by CI on every build; scanning results triaged with SLAs.
- **Acceptance** — SBOM artefact per release, scanning in the pipeline, and a patch SLA by severity.
- **Lifecycle** — Reviewed every release; policy revisited annually.

### T10 · Interoperability, standards and portability · `U`

- **Purpose** — Let data in and out, so users can leave, arrive, and trust you.
- **Requirement** — Import from incumbents, export in an open format, stable identifiers, documented data schema for export, API access where relevant, exit path on request.
- **Options** — CSV export · full API · standard formats (ICS, vCard, JSON Schema, OFX) · no export (rarely defensible and increasingly unlawful).
- **Depends on** — T3, T4, R2.
- **Risks** — Lock-in that repels buyers; exports nobody can use; regulatory exposure (GDPR Art. 20, EU Data Act switching duties).
- **Owner** — Product with engineering.
- **Evidence** — A round trip: export, re-import elsewhere, no data loss.
- **Acceptance** — Documented export with a tested round trip, and an import path for at least one incumbent.
- **Lifecycle** — Format versioned; tested each release that touches the schema.

### T11 · Maintainability, documentation and technical debt · `U`

- **Purpose** — Keep the system comprehensible to someone who was not in the room.
- **Requirement** — Module boundaries, code ownership, ADRs, onboarding doc, runbooks, debt register with cost and trigger, critical-path test coverage.
- **Options** — Strong conventions and linting · modular architecture · pair rotation · documentation-as-code in the repo.
- **Depends on** — T2, D1, O6.
- **Risks** — Key-person dependency; a system nobody can safely change in twelve months; documentation drift.
- **Owner** — Technical lead.
- **Evidence** — A new contributor ships a small change using only the docs; debt items have a repayment trigger.
- **Acceptance** — Architecture and onboarding docs current, debt register live, and coverage on critical paths.
- **Lifecycle** — Debt reviewed each cycle; docs reviewed each quarter for staleness.

### T12 · Technology cost model · `U`

- **Purpose** — Know what each unit of usage costs, before the invoice teaches you.
- **Requirement** — Cost per request, per active user and per tenant; storage growth; egress; AI token spend; third-party per-call fees; budget alerts; quotas and ceilings.
- **Options** — Reserved capacity · on-demand · tiered caching · smaller models for cheaper paths · self-host versus managed.
- **Depends on** — S6, T7, T13.
- **Risks** — Margin erosion as usage grows; a single abusive user consuming the budget; surprise renewal; currency movement.
- **Owner** — Engineering with finance.
- **Evidence** — Cost dashboard reconciled monthly against actual invoices; unit cost tracked per release.
- **Acceptance** — Unit-cost model with alerts at 50/80/100% of budget and a documented degradation policy.
- **Lifecycle** — Monthly review; re-modelled at each pricing or architecture change.

### T13 · AI and ML system design · `C` *(trigger: any model-driven feature, including "just a chatbot")*

- **Purpose** — Treat probabilistic behaviour as an engineering discipline with its own failure modes, costs and law.
- **Requirement** — Build/buy/host decision, model selection against your own eval set, prompt and model versioning, grounding and source freshness, guardrails, prompt-injection defence, PII handling, fallback provider, latency and token budgets, human-in-the-loop for consequential actions, disclosure, audit logging, model deprecation plan.
- **Options** — Foundation model API · fine-tune · self-host small model · classical ML · retrieval over your own corpus · deterministic rules wherever they suffice.
- **Depends on** — R1, R2, R4, T12.
- **Risks** — Hallucination presented as fact; silent quality drift on model upgrade; prompt injection exfiltrating data; cost per request exceeding price; regulatory classification (EU AI Act) and transparency duties.
- **Owner** — Technical lead with product.
- **Evidence** — An evaluation set with pass thresholds in CI; red-team findings resolved; cost and latency measured per request.
- **Acceptance** — Documented eval score, guardrails tested, fallback proven, and a disclosure the user can understand.
- **Lifecycle** — Re-evaluated on every model change; regression set grows with each failure.

---

## Layer 4 — Trust, risk and governance

### R1 · Security architecture and threat model · `U`

- **Purpose** — Decide how the product resists deliberate harm, and prove the controls exist.
- **Requirement** — Assets and actors, entry points, STRIDE-style threat model, controls per threat, object-level authorisation, rate limiting, bot defence, MFA for staff, least privilege, secrets management, encryption in transit and at rest, key rotation.
- **Options** — Baseline hardening (OWASP ASVS L1) · full ASVS L2/L3 · managed security stack · third-party SOC/MDR.
- **Depends on** — T5, T9, R9.
- **Risks** — Business-logic abuse that no scanner detects; broken object-level authorisation; credential stuffing; insider action; unpatched critical CVE.
- **Owner** — Security lead (or technical lead wearing the hat, named explicitly).
- **Evidence** — Threat model with a control against each threat; penetration test or structured self-assessment; authorisation test suite.
- **Acceptance** — Threat model signed, ASVS level chosen and met, and critical findings closed with evidence.
- **Lifecycle** — Threat model reviewed per major feature; pen test annually or before a major enterprise sale.

### R2 · Privacy and personal data · `U`

- **Purpose** — Handle other people's data lawfully, proportionately and reversibly.
- **Requirement** — Data inventory by category, lawful basis per purpose, notice and consent, minimisation, retention schedule, DSAR workflow with SLA, deletion propagation, processor agreements, international transfer mechanisms, DPIA where risk is high.
- **Options** — Data-minimising design · local-only processing · anonymisation/pseudonymisation · consent-heavy model · legitimate-interest model with an LIA.
- **Depends on** — T3, R4, P12.
- **Risks** — No lawful basis for analytics; retention forever by default; deletion that misses backups and vendors; unclear subprocessor chain; children's data.
- **Owner** — Privacy lead (often the founder in small teams, named in writing).
- **Evidence** — ROPA complete, DSAR rehearsed end to end, deletion traced through every store.
- **Acceptance** — Inventory, notice, consent capture, DSAR and deletion all demonstrated once, with records kept.
- **Lifecycle** — Reviewed annually, on each new data category, and on each new market.

### R3 · Legal entity, contracts and terms · `U`

- **Purpose** — Make sure the thing you are building is owned by someone, and that your promises are enforceable.
- **Requirement** — Legal entity, founder IP assignment, contractor and contributor agreements, terms of service, acceptable use, refund and cancellation policy, DPAs, SLA terms, governing law.
- **Options** — Sole trader · limited company · multiple entities per market · open-source foundation.
- **Depends on** — S5, R4, R5.
- **Risks** — Code owned by a contractor; personal liability; terms that contradict product behaviour; unenforceable refunds; no signatory when a vendor needs one.
- **Owner** — Founder with counsel.
- **Evidence** — Signed assignments, published terms, and a contract register with renewal dates.
- **Acceptance** — Entity formed, assignments signed, terms live, and every customer-facing promise reflected in them.
- **Lifecycle** — Reviewed annually and at every pricing or data-practice change.

### R4 · Regulatory and sector compliance · `C` *(trigger: money movement, health, children, education, employment, housing, credit, telecoms, transport, food, safety-critical use, or any EU/UK/Nigeria-operated service)*

- **Purpose** — Identify the laws that actually bind this product, in each market, before they bind it by surprise.
- **Requirement** — Regime register per market with obligations, evidence and owner; licensing where required; regulator contact route; sector-specific validation duties.
- **Options** — Avoid the regulated activity entirely · partner with a licensed provider · obtain a licence · restrict to non-regulated markets.
- **Depends on** — S9, R2, R3.
- **Risks** — "We're just an app" (the most expensive sentence in software); assuming a partner's licence covers your conduct; per-market obligations discovered after launch.
- **Owner** — Founder with counsel; named compliance owner.
- **Evidence** — Written legal opinion or regulator guidance per regime; licence or partner agreement on file.
- **Acceptance** — Regime register complete for launch markets, each obligation mapped to a control and an owner.
- **Lifecycle** — Reviewed quarterly; change watch in R12.

### R5 · Intellectual property, licensing and brand · `U`

- **Purpose** — Own what you use, and protect the name you have chosen.
- **Requirement** — Trademark clearance before launch, domain and handle security, OSS licence obligations, content and image licences, contributor rights, takedown process, monitoring for clones.
- **Options** — Register the mark · rely on common law · licence in rather than build · open-source with a permissive licence.
- **Depends on** — S1, R3, T9.
- **Risks** — Name conflict forcing a rename after launch; copyleft licence contaminating proprietary code; unlicensed stock assets; clone apps on stores.
- **Owner** — Founder with counsel.
- **Evidence** — Clearance search result, licence inventory, and a takedown route tested once.
- **Acceptance** — Clearance recorded, licence inventory complete, and registrar/DMARC controls in place.
- **Lifecycle** — Annual review; monitoring continuous.

### R6 · Safety, abuse, fraud and harm · `C` *(trigger: user-generated content, payments, messaging, minors, physical-world effects, or any free tier)*

- **Purpose** — Decide how the product is attacked and misused, and how harm to users is detected and stopped.
- **Requirement** — Threat actors and fraud vectors, detection rules, rate limits and quotas, reporting and appeals, enforcement ladder, law-enforcement request route, cost-attack limits (SMS pumping, trial farming, referral abuse).
- **Options** — Prevent by design (remove the incentive) · detect and respond · friction/verification · manual review · insurance against residual loss.
- **Depends on** — R1, P10, T5.
- **Risks** — Financial loss from fraud; harm to users; deplatforming; support flooded by abuse; a free tier that funds attackers.
- **Owner** — Trust and safety owner (named, even part-time).
- **Evidence** — Abuse playbooks, detection rules with test cases, and a sampled review of enforcement decisions.
- **Acceptance** — Published policy where users see it, working reporting flow, and measurable response times.
- **Lifecycle** — Rules reviewed monthly in the first quarter, then quarterly.

### R7 · Ethics, fairness and manipulative design · `U`

- **Purpose** — Decide what the product will not do to people, even when it would work commercially.
- **Requirement** — Dark-pattern review, default settings audit, urgency and scarcity claims justified, retention and cancellation parity, algorithmic fairness where decisions affect people, wellbeing considerations, disclosures.
- **Options** — Documented ethics principles · independent review · user research with affected groups · regulatory self-assessment (DSA, FTC guidance).
- **Depends on** — P7, P8, T13.
- **Risks** — Regulatory action on dark patterns; harm to vulnerable users; reputational damage that outlives the feature; team disagreement surfacing late.
- **Owner** — Product with founder.
- **Evidence** — A written list of rejected tactics with reasons; cancellation flow reviewed against sign-up flow.
- **Acceptance** — Ethics review recorded per major release; cancellation as easy as subscription.
- **Lifecycle** — Each major feature; annual principles review.

### R8 · Data governance, quality and records · `U`

- **Purpose** — Ensure decisions rest on data you can trust and records you can produce.
- **Requirement** — Data ownership and stewardship, quality dimensions (accuracy, completeness, timeliness, consistency), lineage, audit logs, records retention, legal hold, analytics governance, access controls on reporting.
- **Options** — Warehouse with contracts · source-of-truth system per domain · manual reconciliation.
- **Depends on** — T3, P12, O4.
- **Risks** — Decisions on bad data; inability to produce records in a dispute; contradictory numbers across dashboards; unauthorised access to reports.
- **Owner** — Data lead (or product in small teams).
- **Evidence** — Metric definitions tested against source data; reconciliation performed once per quarter.
- **Acceptance** — One definition per metric, one owner per dataset, and an audit trail for privileged access.
- **Lifecycle** — Quarterly quality review; retention enforced automatically.

### R9 · Continuity, incident response and disaster recovery · `U`

- **Purpose** — Decide what happens on the worst day, and practise it before it arrives.
- **Requirement** — Severity matrix, roles and paging, comms templates (users, regulators, partners, press), notification duties and deadlines, RTO/RPO, restore drills, dependency-outage playbooks, status page.
- **Options** — Single-region with backups · multi-region · active-active · manual failover with documented runbook.
- **Depends on** — T6, T8, R4.
- **Risks** — Untested backups; late regulatory notification; no named incident commander; comms written during the incident.
- **Owner** — Technical lead with founder.
- **Evidence** — A restore performed and timed; an incident simulation run; templates reviewed by counsel.
- **Acceptance** — Documented RTO/RPO met in a drill, notification timelines known, and on-call rota published.
- **Lifecycle** — Drill twice yearly; plan revised after every real incident.

### R10 · Age, minors and vulnerable users · `C` *(trigger: any audience that may include under-18s, or users with cognitive, vision, hearing or motor impairments, or financial vulnerability)*

- **Purpose** — Decide who must be kept out, protected or served differently.
- **Requirement** — Age assurance proportionate to risk, parental consent, content and spending limits, safeguarding process, reporting route, accessibility for cognitive and sensory needs, financial-vulnerability handling.
- **Options** — Age gate · estimated age assurance · verified age · minors excluded by design · supervised accounts.
- **Depends on** — R2, R4, P9.
- **Risks** — Child harm; statutory breach (COPPA, UK Online Safety Act, equivalents); exploitative monetisation; inaccessible emergency routes.
- **Owner** — Founder with counsel and safety lead.
- **Evidence** — Documented assurance method with its false-positive and false-negative rate; safeguarding flow tested.
- **Acceptance** — Policy published, controls live, and a named safeguarding contact.
- **Lifecycle** — Annual review; immediately on any incident.

### R11 · Insurance, liability and assurance · `C` *(trigger: handling money, personal data at scale, professional advice, or selling to organisations)*

- **Purpose** — Transfer the risks you cannot eliminate, and buy assurance only when someone requires it.
- **Requirement** — Professional indemnity, cyber, public liability as applicable; penetration test cadence; bug bounty or disclosure policy; certifications when a named customer demands them.
- **Options** — Self-insure · standard policies · SOC 2 Type I/II · ISO 27001 · sector certifications (HITRUST, PCI attestation).
- **Depends on** — R1, R3, R4.
- **Risks** — Buying certificates instead of controls; an unfunded liability; a customer security review you cannot pass; insurance voided by an undisclosed practice.
- **Owner** — Founder.
- **Evidence** — Policy schedule with coverage limits read against real exposure; certification scope defined before purchase.
- **Acceptance** — Cover in place before launch revenue, and a disclosure policy published.
- **Lifecycle** — Annual renewal; certification surveillance audits.

### R12 · Compliance operations and change watch · `U`

- **Purpose** — Keep obligations met over time, when nobody is watching.
- **Requirement** — Compliance calendar (renewals, filings, tax, certifications, policy reviews), evidence store, regulatory change watch, staff training, supplier due diligence.
- **Options** — Manual calendar · compliance platform · outsourced DPO/vCIO · annual external audit.
- **Depends on** — R4, O8, O11.
- **Risks** — Silent expiry; a law changing under you (AI Act, Cyber Resilience Act, Data Act, post-quantum migration, store policy); training that never happens.
- **Owner** — Compliance owner (named).
- **Evidence** — Calendar with owners and lead times; change-watch notes with a decision per change.
- **Acceptance** — Calendar live, evidence store populated, and one change-watch review completed.
- **Lifecycle** — Monthly review; annual external check.

---

## Layer 5 — Delivery and market launch

### D1 · Team, roles, ownership and decision rights · `U`

- **Purpose** — Make it impossible for an area to have no owner.
- **Requirement** — Named owner per planning area, decision rights (RACI/DACI), capacity against scope, hiring plan, credential ownership, contractor boundaries.
- **Options** — Founder-led with specialists · small cross-functional team · outsourced build with internal product · agency plus in-house maintenance.
- **Depends on** — S7, D3.
- **Risks** — Founder bottleneck; unowned areas discovered at launch; agency owns the accounts and the knowledge.
- **Owner** — Founder.
- **Evidence** — Ownership table complete, credentials in a shared vault, and every person able to state what they decide.
- **Acceptance** — 100% of areas have a named owner and a decision right recorded.
- **Lifecycle** — Reviewed quarterly and at every hire or departure.

### D2 · Delivery model and cadence · `U`

- **Purpose** — Choose a rhythm that produces a usable increment often enough to learn.
- **Requirement** — Iteration length, definition of ready and done, review and demo cadence, estimation approach, documentation expectations, quality gates inside the loop.
- **Options** — Weekly increments · two-week sprints · continuous flow with WIP limits · fixed-time variable-scope (Shape Up).
- **Depends on** — D5, D6, T6.
- **Risks** — Process theatre; months without a shippable increment; estimates treated as commitments; quality gates skipped under pressure.
- **Owner** — Delivery lead.
- **Evidence** — Increments demonstrable to a user each cycle; cycle-time trend visible.
- **Acceptance** — Written cadence, working demo rhythm, and a definition of done that includes accessibility, instrumentation and error states.
- **Lifecycle** — Retrospective each cycle; method revisited quarterly.

### D3 · Plan, milestones and critical path · `U`

- **Purpose** — Sequence the work so that the things with long lead times start first.
- **Requirement** — Milestones with entry/exit criteria, dependency graph, critical path including external approvals (store review, OAuth verification, payment KYB, SMS registration, certification, sector licence), buffer.
- **Options** — Date-driven launch · scope-driven launch · gate-driven launch (recommended) · staged regional launch.
- **Depends on** — S7, D7, R4.
- **Risks** — Launch date set before approvals are known; critical path hidden in a spreadsheet; no buffer for rejection and appeal.
- **Owner** — Delivery lead.
- **Evidence** — Each long-lead item has a confirmed duration from the provider and a start date already passed or scheduled.
- **Acceptance** — Plan shows critical path, named approvals with lead times, and buffer proportional to uncertainty.
- **Lifecycle** — Re-planned weekly; re-baselined monthly.

### D4 · Budget, procurement and vendors · `U`

- **Purpose** — Buy well, and know how to leave.
- **Requirement** — Build-versus-buy costs, contract terms, exit clauses, security and privacy review of vendors, payment terms, currency, renewal dates, spend approvals.
- **Options** — Monthly plans · annual with discount · usage-based · open-source self-hosted · agency retainer.
- **Depends on** — S6, T12, O11.
- **Risks** — Auto-renewal; price escalation; vendor security posture; data stranded at a vendor; procurement bypassed in a hurry.
- **Owner** — Founder with finance.
- **Evidence** — Vendor register with cost, terms, DPA and exit route; security questionnaire completed for anything touching personal data.
- **Acceptance** — Every vendor in the register with a renewal date and an exit path.
- **Lifecycle** — Reviewed before each renewal; annual negotiation.

### D5 · Quality assurance and test strategy · `U`

- **Purpose** — Spend testing effort where failure would hurt, not where testing is easy.
- **Requirement** — Risk-based pyramid, critical-path end-to-end tests, device and browser matrix from real data, network-condition tests, accessibility, security, performance, UAT, realistic non-production data.
- **Options** — Automated-heavy · manual exploratory · contract and property-based testing · crowd-testing · beta programme.
- **Depends on** — P4, P5, P9.
- **Risks** — Testing the happy path; flaky suites nobody trusts; production PII in staging; regressions on the payment path.
- **Owner** — QA lead or engineering.
- **Evidence** — Coverage map from requirement to test; flake rate measured; a regression run timed.
- **Acceptance** — Critical paths covered end to end, matrix documented, and no known critical defect open at release.
- **Lifecycle** — Suite reviewed each quarter; tests deleted when they stop earning their runtime.

### D6 · Release management and change control · `U`

- **Purpose** — Make change safe and reversible, including the changes that touch data.
- **Requirement** — Versioning, staged rollout, feature flags, kill switches, rollback (code and data), hotfix path, change approval for risky classes, release notes, store cadence differences.
- **Options** — Continuous deployment · scheduled release train · phased store rollout · canary by cohort.
- **Depends on** — T6, T8, D7.
- **Risks** — Unreversible migration; rollout to 100% by default; no kill switch for a bad feature; Friday deploys without cover.
- **Owner** — Engineering.
- **Evidence** — Rollback rehearsed including data; flag inventory with owners and expiry dates.
- **Acceptance** — Documented process, rollback drill completed, and flags with expiry dates.
- **Lifecycle** — Reviewed each release; flags cleared quarterly.

### D7 · Distribution and store readiness · `U`

- **Purpose** — Meet the rules of every channel that stands between you and the user.
- **Requirement** — Listing assets and metadata, privacy labels and data-safety declarations, age rating, review notes and demo account, target API levels, testing-track requirements, enterprise or private distribution, web indexing, app signing keys and account recovery.
- **Options** — Public stores · enterprise/private distribution · web-only · OEM pre-install · partner marketplace.
- **Depends on** — T1, P10, R2.
- **Risks** — Rejection at the worst moment; policy change forcing rework; lost signing keys; account recovery impossible; listing that does not convert.
- **Owner** — Product with engineering.
- **Evidence** — Pre-submission checklist against current published guidelines; screenshots and metadata tested with users.
- **Acceptance** — Submission package complete, accounts under organisation ownership with 2FA, keys escrowed.
- **Lifecycle** — Policy watch each quarter; assets refreshed with each major release.

### D8 · Launch readiness and go-to-market execution · `U`

- **Purpose** — Decide, on evidence, that you are ready — and have a plan for the day it goes wrong.
- **Requirement** — Launch type (internal, soft, beta, general), readiness review across all layers, rollback owner, comms plan, capacity for the spike, support staffing, real-money test of the purchase path.
- **Options** — Silent launch · waitlist-gated beta · staged by region · big-bang public launch.
- **Depends on** — D5, D6, D11, all gates.
- **Risks** — Launching to silence; launching into collapse; payment path untested with real money; no one empowered to stop it.
- **Owner** — Founder with delivery lead.
- **Evidence** — Gate checklist signed; a real transaction completed end to end; load test passed; support rota staffed.
- **Acceptance** — Go/no-go review recorded with named approver and a written rollback trigger.
- **Lifecycle** — Every launch, including the small ones.

### D9 · Marketing, acquisition and positioning · `C` *(trigger: any product that must be discovered, not assigned)*

- **Purpose** — Reach the people who have the problem, at a cost the model can bear.
- **Requirement** — Positioning and proof points, channel tests with CAC ceilings and stop rules, content and SEO/ASO, partnerships, PR, referral with fraud controls, attribution that respects consent.
- **Options** — Organic content · paid acquisition · community · partnerships and resellers · product-led virality · outbound sales.
- **Depends on** — S4, S5, D10.
- **Risks** — Paid acquisition on unproven retention; a channel that cannot scale; attribution fantasy; referral fraud.
- **Owner** — Growth lead (or founder).
- **Evidence** — At least one channel with measured CAC and cohort quality; creative tested before spend scales.
- **Acceptance** — Channel plan with budgets, stop rules, and a measurement method that survives a consent banner.
- **Lifecycle** — Monthly channel review; creative refreshed quarterly.

### D10 · Onboarding, activation and retention design · `U`

- **Purpose** — Get a new user to first value fast, then give them a reason to return.
- **Requirement** — Time-to-first-value target, activation definition, progressive disclosure, import from incumbents, empty-state coaching, habit trigger, notification strategy with caps, churn instrumentation.
- **Options** — Guided setup · template-first · import-first · concierge onboarding for high-value users · self-serve with tooltips.
- **Depends on** — P2, P7, P12.
- **Risks** — Leaky bucket; onboarding that teaches the UI instead of the outcome; notification fatigue causing uninstalls.
- **Owner** — Product with growth.
- **Evidence** — Funnel measured to activation; cohort curves after the onboarding change.
- **Acceptance** — Activation metric defined and instrumented, with a target and a current value.
- **Lifecycle** — Reviewed monthly in the first quarter; experiments prioritised by cohort impact.

### D11 · Support readiness and service design · `U`

- **Purpose** — Make help reachable, fast and affordable before you need it.
- **Requirement** — Channels and hours, response targets, help centre for the top twenty questions, macros, escalation to engineering and legal, refund handling, status page, language coverage, self-service.
- **Options** — Email only · in-app chat · phone · community forum · outsourced tier one with in-house tier two.
- **Depends on** — S6, O2, P7.
- **Risks** — Support cost per user exceeding margin; founder as bottleneck; refunds promised but not enforceable; silence during outages.
- **Owner** — Support lead (named).
- **Evidence** — Top twenty questions documented with answers; one week of simulated tickets triaged.
- **Acceptance** — Channels live, targets published, macros ready, and escalation path tested once.
- **Lifecycle** — Monthly review of volume, themes and cost per ticket.

### D12 · Documentation, training and handover · `U`

- **Purpose** — Ensure the product can be run by someone other than its creator.
- **Requirement** — User documentation, admin documentation, internal runbooks, training for staff and partners, credential handover, source and asset ownership, licence and account inventory.
- **Options** — Docs in the repo · help centre · video walkthroughs · formal handover pack for agencies and buyers.
- **Depends on** — T11, D1, O12.
- **Risks** — Knowledge concentrated in one person; an agency holding accounts; a buyer's due diligence failing on missing documents.
- **Owner** — Delivery lead.
- **Evidence** — A new team member completes a defined task using only the documentation.
- **Acceptance** — Documentation set complete, credentials transferred to the organisation, and training delivered once.
- **Lifecycle** — Reviewed each quarter; handover pack refreshed before any sale or transition.

---

## Layer 6 — Operations and evolution

### O1 · Monitoring, observability and SLOs · `U`

- **Purpose** — Know the product is healthy before a user tells you it is not.
- **Requirement** — Logs, metrics, traces, dashboards, alerts linked to runbooks, error tracking, synthetic checks, SLOs with error budgets, cost monitoring, uptime and status page.
- **Options** — Managed observability · open-source stack · vendor per signal · minimal (uptime plus errors) at small scale.
- **Depends on** — T8, P5, R9.
- **Risks** — Alert fatigue; blind spots in the paths users actually take; no baseline so no trend; monitoring cost exceeding value.
- **Owner** — Engineering.
- **Evidence** — One alert per critical symptom; dashboards reviewed weekly; an injected fault detected within the SLO.
- **Acceptance** — SLOs live, alerts routed to a person, and a dashboard someone actually reads.
- **Lifecycle** — Alerts pruned quarterly; SLOs reviewed monthly.

### O2 · Support operations and feedback loops · `U`

- **Purpose** — Turn individual complaints into product decisions.
- **Requirement** — Ticket triage and tagging, theme analysis cadence, closed loop to users, roadmap intake, knowledge-base upkeep, satisfaction measurement.
- **Options** — Tag taxonomy · monthly theme review · in-product feedback · advisory group of users.
- **Depends on** — D11, O7.
- **Risks** — Feedback never reaching product; the loudest customer setting the roadmap; help content drifting out of date.
- **Owner** — Support lead with product.
- **Evidence** — Monthly theme report with counts and three decisions it informed.
- **Acceptance** — Taxonomy in use, monthly review happening, and users told what shipped.
- **Lifecycle** — Monthly; taxonomy revisited quarterly.

### O3 · Incident management and postmortems · `U`

- **Purpose** — Respond consistently, and convert each failure into a durable change.
- **Requirement** — Severity definitions, on-call and escalation, incident commander role, comms templates, timeline capture, blameless postmortem with one owned change, review cadence.
- **Options** — Follow-the-sun rota · single on-call · outsourced NOC for detection · manual escalation at small scale.
- **Depends on** — R9, O1.
- **Risks** — Repeat incidents; blame culture suppressing reporting; no owner for the fix; slow customer comms.
- **Owner** — Technical lead.
- **Evidence** — Postmortems with dated actions; recurrence rate falling.
- **Acceptance** — Severity matrix published, rota staffed, and every SEV-1 has a closed action.
- **Lifecycle** — Reviewed monthly; templates updated from real events.

### O4 · Analytics, KPIs and business review · `U`

- **Purpose** — Run the business on numbers that are defined, trusted and acted upon.
- **Requirement** — North-star tree, weekly metrics review, cohort retention, unit economics, churn-reason coding, data-quality checks, dashboard ownership, monthly business review.
- **Options** — Warehouse plus BI · product analytics tool · spreadsheet at small scale (with a named source of truth).
- **Depends on** — P12, R8, S8.
- **Risks** — Vanity dashboards; numbers nobody trusts; no decision rights attached to the review.
- **Owner** — Founder or product lead.
- **Evidence** — Every metric has a definition, owner and threshold; decisions logged from reviews.
- **Acceptance** — One dashboard, one source of truth, and a review that produces decisions.
- **Lifecycle** — Weekly, monthly, quarterly cadence documented.

### O5 · Revenue operations and lifecycle marketing · `C` *(trigger: any paid offering)*

- **Purpose** — Stop revenue leaking through failed payments, silent churn and billing errors.
- **Requirement** — Billing health monitoring, dunning, involuntary churn recovery, refunds and chargebacks, plan changes and proration, invoicing, tax filings, price-increase process, winback.
- **Options** — Managed billing platform · in-house billing · store billing · hybrid.
- **Depends on** — S5, S6, R3.
- **Risks** — Failed payments unnoticed for months; tax not remitted; refund policy inconsistent with terms; price increase mishandled.
- **Owner** — Finance with product.
- **Evidence** — Recovery rate on failed payments; reconciliation of billing system against bank.
- **Acceptance** — Dunning configured, reconciliation monthly, and tax obligations mapped to filings.
- **Lifecycle** — Monthly reconciliation; annual pricing review.

### O6 · Maintenance, patching and debt repayment · `U`

- **Purpose** — Prevent slow rot from becoming a forced emergency.
- **Requirement** — Dependency update cadence, OS and API deprecation tracking, security patch SLA by severity, debt budget per cycle, feature deprecation, certificate and domain renewals.
- **Options** — Automated dependency updates with review · scheduled maintenance windows · rewrite when cost of change exceeds cost of replacement.
- **Depends on** — T9, T11, O8.
- **Risks** — Forced emergency upgrades; unpatched critical vulnerability; accumulated debt that blocks hiring.
- **Owner** — Technical lead.
- **Evidence** — Patch SLA met over a quarter; debt register shrinking or holding.
- **Acceptance** — Cadence documented, SLA tracked, and a fixed share of each cycle reserved.
- **Lifecycle** — Continuous; reviewed monthly.

### O7 · Roadmap, experimentation and product evolution · `U`

- **Purpose** — Decide what changes next, on evidence, and what gets removed.
- **Requirement** — Now/next/later roadmap, experiment discipline (hypothesis, metric, sample size, guardrail), feedback intake, kill criteria for features, innovation budget.
- **Options** — Continuous discovery · quarterly planning · bet-based portfolio · customer-request-driven.
- **Depends on** — O2, O4, S8.
- **Risks** — Roadmap by loudest voice; experiments that cannot reach significance; features never sunset.
- **Owner** — Product.
- **Evidence** — Experiment log with outcomes, including the failures; usage data for features marked for removal.
- **Acceptance** — Roadmap published with rationale and a sunset list.
- **Lifecycle** — Quarterly planning; monthly experiment review.

### O8 · Compliance calendar and policy upkeep · `U`

- **Purpose** — Keep promises and obligations current as the product and the law change.
- **Requirement** — Renewal and filing calendar, policy review dates, certification surveillance, training refreshers, evidence refresh, regulator change watch.
- **Options** — Shared calendar with owners · compliance tooling · outsourced compliance manager.
- **Depends on** — R12, R4.
- **Risks** — Expiry nobody noticed; policies describing a product that no longer exists; audit evidence out of date.
- **Owner** — Compliance owner.
- **Evidence** — Calendar with lead times; policy review commit history.
- **Acceptance** — No expired obligation; policies reviewed within their stated period.
- **Lifecycle** — Monthly check; annual deep review.

### O9 · International expansion operations · `C` *(trigger: entering a second market)*

- **Purpose** — Enter new markets without discovering their requirements after launch.
- **Requirement** — Per-market legal and tax position, payment methods, language and support hours, data residency and transfer, local pricing, store presence, entity or partner needs.
- **Options** — Direct expansion · partner/reseller · localisation only · licence to a local operator.
- **Depends on** — S9, P11, R4.
- **Risks** — No local payment method; support outside local hours; tax registration missed; price arbitrage across stores.
- **Owner** — Founder with ops.
- **Evidence** — Market entry checklist completed per market with named owners.
- **Acceptance** — Checklist signed off before any marketing spend in that market.
- **Lifecycle** — Per entry; annual review of market performance.

### O10 · Migrations, portability and platform changes · `U`

- **Purpose** — Change foundations without losing data or trust.
- **Requirement** — Migration plan with rollback, dual-write or shadow-read where needed, export before migration, compatibility guarantees, OS/API deprecation dates, re-platform criteria.
- **Options** — Big-bang with maintenance window · phased with feature flags · parallel run · vendor-assisted migration.
- **Depends on** — T3, T10, T6.
- **Risks** — Irreversible migration; silent data loss; forced re-platform due to a vendor or OS deadline.
- **Owner** — Technical lead.
- **Evidence** — Rehearsal on a copy of production with row counts and checksums reconciled.
- **Acceptance** — Migration rehearsed, rollback tested, and communication prepared.
- **Lifecycle** — Each migration; annual review of deprecation risk.

### O11 · Vendor lifecycle and renewals · `U`

- **Purpose** — Keep dependencies beneficial, and be able to leave any of them.
- **Requirement** — Vendor register with cost, owner, SLA, DPA, data location, lock-in and exit plan; renewal calendar; price-change watch; offboarding and data deletion; concentration limits.
- **Options** — Multi-vendor for critical paths · single vendor for simplicity · open-source with support contract.
- **Depends on** — D4, T12, R2.
- **Risks** — Auto-renewal; price shock; vendor acquisition or shutdown; data stranded or retained beyond contract.
- **Owner** — Founder with engineering.
- **Evidence** — Register complete, renewal dates in the calendar with lead times, one exit rehearsed.
- **Acceptance** — Every vendor has an owner and an exit note; deletion confirmed in writing at offboarding.
- **Lifecycle** — Reviewed before each renewal; annually in full.

### O12 · Succession, transfer and continuity · `U`

- **Purpose** — Ensure the product survives the absence or departure of any single person.
- **Requirement** — Credential ownership, documentation, key-person cover, escrow of source and keys, succession plan, sale or handover readiness pack.
- **Options** — Shared ownership of every domain · documentation-first · escrow agreements · advisory support.
- **Depends on** — D1, D12.
- **Risks** — Single point of failure in a person; accounts in someone's personal name; due diligence failure during a sale.
- **Owner** — Founder.
- **Evidence** — A named deputy for every critical domain; access recovery tested once without the primary holder.
- **Acceptance** — Succession table complete and credentials recoverable by the organisation.
- **Lifecycle** — Reviewed at each hire, departure and annually.

### O13 · Retirement, wind-down and data disposition · `U`

- **Purpose** — End the product deliberately, rather than letting it decay.
- **Requirement** — End-of-life notice period, export window, refunds for prepaid periods, deletion with certification, store delisting, contract termination, domain and email continuity, statutory retention conflicts, archive strategy.
- **Options** — Sell or transfer · open-source and hand over · graceful shutdown with migration support · immediate closure.
- **Depends on** — R3, T10, O11.
- **Risks** — Abandoned personal data; users stranded without their content; legal retention duties colliding with deletion promises; brand damage that follows the founder.
- **Owner** — Founder.
- **Evidence** — Written wind-down plan with dates and named executor; a deletion certificate per system.
- **Acceptance** — Plan exists and is reviewed annually, even if never used.
- **Lifecycle** — Annual review until invoked.

---

## Closing an area, and when "not applicable" is legitimate

- **Universal (`U`)** areas are closed by evidence, never by silence. "We decided not to" is a
  valid closure only if the decision, its reason and its owner are in the decision register.
- **Conditional (`C`)** areas are closed either by evidence or by a recorded trigger check:
  which question in `ASSESSMENT.md` was asked, what answer was given, and who confirmed it.
- **Three states per area**: *open* (no decision), *decided* (decision recorded, not yet
  implemented), *closed* (acceptance evidenced). Gates care about the difference between the
  last two.
- **No area is ever fully retired.** Each has a *Lifecycle* line precisely because closure is a
  point in time, not a permanent state.

## How the layers constrain each other

| If this changes… | …these must be re-examined |
| --- | --- |
| Promise or segment (S1, S3) | S4, S5, P1–P3, D9 |
| Pricing metric (S5) | S6, P1, T12, O5, R3 |
| Data category (R2) | T3, P12, R4, R12, O8 |
| Platform (T1) | D7, P5, T8, O6, O10 |
| Model or AI provider (T13) | T12, R1, R2, R4, O11 |
| Market (S9) | P11, R4, O9, O5, D7 |
| Team size or structure (D1) | D2, D3, S7, O12 |

## What this framework deliberately does not do

- It does not decide anything. It forces decisions into the open, with an owner and a date.
- It does not replace counsel, auditors or regulators. It tells you where they are needed and
  what to ask them.
- It does not assume an industry, business model, platform or scale. `ASSESSMENT.md` supplies
  that context; the framework only supplies the questions.
- It does not claim completeness. It claims a **system for finding what is missing**, which is
  the only honest form of completeness available.
