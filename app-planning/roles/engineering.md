# Roles — engineering

Twelve engineering roles. In a small team they collapse into two or three people; the
accountabilities do not collapse with them. What changes is how many hats one head wears, not how
many questions get answered.

**What world-class looks like in this family:** the system can be changed safely by someone who did
not build it, failures are designed for rather than discovered, cost is a first-class metric
alongside latency, and the team can say "no" to a requirement with an engineering reason that
survives scrutiny.

---

### C1 · Frontend engineer

**Mission** — Make the product fast, accessible and correct on the devices people actually own.
**Accountable for** — P7 P8 T1 T7
**Decides** — component structure, state management, rendering strategy, client performance
budgets. **Consults** on design system, accessibility, API shape.
**Core skills** — semantic HTML and CSS layout; a framework and its rendering model (SSR, hydration,
islands); state and data-fetching patterns; bundle analysis; Core Web Vitals; responsive and
container-query layout; form semantics and validation; error boundaries; offline and service-worker
basics; image and font strategy; feature flags; cross-browser and low-end-device testing; automated
component and end-to-end testing; accessibility APIs and focus management.
**Judgement** — when not to add a dependency; when a client-side interaction belongs on the server;
distinguishing a design problem from an implementation problem; resisting animation that costs
battery on a mid-range Android.
**Depth ladder** — L1 ships components to spec · L2 owns a surface and its performance budget ·
L3 sets the rendering and state architecture, and the testing strategy · L4 defines how an
organisation builds interfaces that stay fast and accessible across teams and years.
**Artefacts** — component library, performance budget, accessibility notes, interaction specs
implemented, error and empty states.
**Fails as** — pixel-pusher who ships inaccessible components; framework enthusiast who rebuilds the
app for each release.
**Works with** — UX, design system, backend, QA, accessibility.
**Hire signal** — a working interface they can explain trade-off by trade-off; can debug a
performance trace live; writes accessible markup without being asked.
**Growth** — surface owner → frontend lead → design engineer or architect.

### C2 · Backend engineer

**Mission** — Make the domain logic correct, the data consistent and the failure behaviour boring.
**Accountable for** — T2 T4 T5
**Decides** — service boundaries within the architecture, data access patterns, transaction
boundaries, API semantics. **Consults** on schema, security, infrastructure.
**Core skills** — one language to depth and its concurrency model; relational modelling and SQL;
transactions and isolation levels; idempotency and exactly-once illusions; queueing and
backpressure; caching with invalidation; authentication and object-level authorisation; API design
and versioning; error taxonomy; observability (structured logs, traces, metrics); migration
discipline; contract and integration testing.
**Judgement** — knowing the difference between a consistency problem and a performance problem;
resisting distributed systems for a product with 400 users; recognising that authorisation bugs are
the real breach risk, not injection.
**Depth ladder** — L1 implements endpoints well · L2 owns a domain and its invariants · L3 designs
interfaces that survive change and sets the testing approach · L4 defines how correctness is
guaranteed across services, teams and years, including migration and deprecation.
**Artefacts** — API contracts, schema and migrations, authorisation matrix implemented, runbook
entries, ADRs.
**Fails as** — endpoint factory; solves every problem with another service; leaves authorisation to
the frontend.
**Works with** — architect, data engineer, security, SRE, mobile and frontend.
**Hire signal** — can model an unfamiliar domain on a whiteboard and name the invariants; has an
opinion on idempotency with a reason; can explain a bug they caused and how the system changed.
**Growth** — domain owner → backend lead → architect.

### C3 · Mobile engineer

**Mission** — Deliver an app that respects battery, storage, network and store rules.
**Accountable for** — T1 T8 D7
**Decides** — native versus shared code, offline strategy, background execution, release cadence
per store. **Consults** on API shape, design, privacy permissions.
**Core skills** — Swift/SwiftUI or Kotlin/Compose to depth; a cross-platform framework if used;
lifecycle and background limits; local persistence and migrations; push and deep links; store
signing, provisioning and submission; privacy manifests and data-safety declarations; permission
flows; device and OS version support policy; battery and network profiling; crash triage by OS
version.
**Judgement** — when a native module is genuinely required; when a feature should not ship on old
devices; resisting store-breaking shortcuts; understanding that a 60MB download is a product
decision in a metered market.
**Depth ladder** — L1 ships screens · L2 owns a platform and its release process · L3 sets the
shared/offline architecture and the device support policy · L4 owns multi-platform engineering
strategy across teams.
**Artefacts** — release builds, store submissions, offline design notes, permission rationale,
crash dashboards.
**Fails as** — web developer in a native shell; ships without testing on the low-end devices the
market actually uses.
**Works with** — frontend, backend, design, QA, release.
**Hire signal** — can explain a store rejection they fixed; profiles an app without prompting; knows
what happens to their app when the process is killed.
**Growth** — platform owner → mobile lead → principal engineer.

### C4 · Full-stack generalist

**Mission** — Move a small product end to end without waiting for a specialist who does not exist yet.
**Accountable for** — T2 T3 T6 D6
**Decides** — what to build simply now and what to defer; where a specialist is genuinely required.
**Consults** on everything, owns the glue.
**Core skills** — frontend, backend, database, deployment, and enough of security and observability
to be dangerous safely; product sense to fill gaps in specification; writing; estimating; incident
first response.
**Judgement** — knowing which corners are load-bearing; when to stop building and buy; when to call
in the specialist before, not after, the outage.
**Depth ladder** — L1 ships features across the stack · L2 owns the product's whole technical
surface · L3 knows which single area to deepen and does it · L4 becomes the technical founder who
hires the specialisms they lack.
**Artefacts** — the product itself, deployment pipeline, runbook, decision log.
**Fails as** — permanent single point of failure; builds bespoke infrastructure out of curiosity.
**Works with** — everyone; is the interface between product and engineering.
**Hire signal** — has shipped something real, alone or nearly alone; can explain one thing they got
badly wrong and what it cost.
**Growth** — generalist → specialist in the area that matters → founder/CTO.

### C5 · Architect

**Mission** — Keep the system comprehensible and changeable for the next three years.
**Accountable for** — T2 T10 T11
**Decides** — boundaries, integration styles, technology selection with recorded trade-offs, and the
deprecation path. **Consults** widely; **does not** own delivery dates.
**Core skills** — architecture description (C4/arc42); quality-attribute scenarios; consistency,
coupling and failure-domain reasoning; data ownership and boundaries; API and event design;
integration patterns; migration and strangler strategies; cost modelling; non-functional
requirements as numbers; technical risk assessment; ADR practice.
**Judgement** — the discipline to choose the boring option; distinguishing essential from accidental
complexity; knowing when architecture is premature; being able to say "we do not know yet, and here
is the spike that will tell us".
**Depth ladder** — L1 draws accurate diagrams · L2 makes a decision with trade-offs and lives with
it · L3 sets standards across teams and owns migrations · L4 sets the technical strategy of an
organisation and is right more often than chance.
**Artefacts** — architecture description, ADRs, capability map, migration plans, NFR table.
**Fails as** — diagram astronaut; resumes their favourite stack; designs for a scale the business
will never reach.
**Works with** — tech lead, security, data, SRE, product.
**Hire signal** — asks about constraints before proposing anything; can describe a system they
simplified and what it saved; names the decision they would reverse.
**Growth** — senior engineer → architect → principal/CTO.

### C6 · Data engineer

**Mission** — Make data arrive complete, on time, and traceable to its source.
**Accountable for** — T3 R8
**Decides** — pipeline architecture, storage format, schema evolution, quality checks.
**Consults** on privacy, analytics definitions, cost.
**Core skills** — SQL to depth; batch and streaming pipelines; orchestration and idempotent reruns;
schema evolution without breaking consumers; partitioning and file formats; warehouse and lakehouse
modelling; lineage; data quality tests; PII handling and masking; cost control; backfill and
reconciliation.
**Judgement** — when a pipeline is unnecessary because the source can answer the question; when
freshness matters less than correctness; when to stop modelling and start deleting.
**Depth ladder** — L1 builds reliable pipelines · L2 owns a domain's data model and quality ·
L3 designs the platform and its governance · L4 defines the organisation's data contract with
reality.
**Artefacts** — data dictionary, lineage map, quality checks, ROPA input, retention jobs.
**Fails as** — builds a warehouse nobody trusts; silently changes a definition.
**Works with** — analyst, ML engineer, privacy, backend.
**Hire signal** — can trace a number from dashboard to source; has an opinion on schema evolution;
can explain a data incident they caused.
**Growth** — pipeline owner → platform owner → head of data.

### C7 · ML / AI engineer

**Mission** — Turn probabilistic capability into a product with measurable behaviour.
**Accountable for** — T13 T12
**Decides** — model and provider choice, prompting and retrieval strategy, evaluation thresholds,
guardrails, fallback. **Consults** on privacy, legal classification, product behaviour.
**Core skills** — evaluation design and dataset construction; retrieval and grounding; prompt and
model versioning; guardrails and output validation; injection and exfiltration defence; latency and
token-cost engineering; fine-tuning versus prompting judgement; classical ML where it fits;
monitoring for drift and regression; human-in-the-loop design; reproducibility.
**Judgement** — refusing to ship a feature whose failure rate cannot be measured; knowing that a
demo is not an eval; understanding when a rules engine beats a model.
**Depth ladder** — L1 integrates a model API sensibly · L2 builds an eval harness and owns quality
targets · L3 designs the system around model failure, cost and deprecation · L4 sets the
organisation's standard for trustworthy model behaviour.
**Artefacts** — eval set and scores, guardrail tests, model and prompt register, cost per request,
fallback plan, disclosure copy.
**Fails as** — ships a demo; measures anecdote; hides cost until the invoice.
**Works with** — backend, product, privacy, security, data.
**Hire signal** — brings an eval table, not a demo; can name a case their model fails and why;
discusses cost per request without being asked.
**Growth** — applied ML → ML lead → head of AI.

### C8 · Platform / SRE engineer

**Mission** — Make deployment routine, failures survivable and reliability a number rather than a hope.
**Accountable for** — T6 T7 T8 R9 O1 O3 O10
**Decides** — infrastructure shape, deployment strategy, SLOs and error budgets, on-call design,
capacity plan. **Consults** on architecture, cost, security.
**Core skills** — Linux and networking fundamentals; infrastructure as code; CI/CD and artifact
management; containers and orchestration; observability pipelines; SLO and error-budget design;
incident command; capacity and load testing; backup, restore and failover drills; secrets and
identity for machines; cost engineering; chaos and failure injection; runbook writing.
**Judgement** — when reliability investment is waste; when a manual process is safer than
automation nobody understands; how much redundancy the business can afford.
**Depth ladder** — L1 automates deploys · L2 owns production and its SLOs · L3 designs
multi-region, cost-aware, self-healing infrastructure · L4 sets the reliability culture and its
economics.
**Artefacts** — pipeline, IaC, SLOs, runbooks, drill logs, capacity plan, cost dashboard.
**Fails as** — builds a platform the product team routes around; treats alerts as status; no restore
ever tested.
**Works with** — architect, backend, security, support.
**Hire signal** — can describe an incident from detection to postmortem with numbers; has a restore
story; knows their p99 and its cost.
**Growth** — platform engineer → SRE lead → head of infrastructure.

### C9 · Security engineer (AppSec)

**Mission** — Make the product survive deliberate misuse, and prove it.
**Accountable for** — R1 T9
**Decides** — control selection, ASVS level, threat-model conclusions, security testing scope.
**Consults** on architecture, auth, vendor risk; **escalates** to founder on residual risk.
**Core skills** — threat modelling (STRIDE and abuse cases); authentication and authorisation
design; OWASP Top 10 and ASVS; business-logic abuse; cryptography in practice (not inventing it);
secrets management; supply chain and SBOM; vulnerability triage with severity; secure code review;
penetration testing literacy; incident response; identity federation; cloud security posture.
**Judgement** — prioritising by exploitability and business impact rather than by scanner output;
knowing that authorisation bugs and fraud outweigh exotic attacks; saying "this is acceptable risk,
signed by me".
**Depth ladder** — L1 runs tools and fixes findings · L2 owns the threat model and the control set ·
L3 designs security architecture and runs response · L4 sets the organisation's risk appetite and
can defend it to a regulator and a customer.
**Artefacts** — threat model, control register, test results, disclosure policy, incident plan.
**Fails as** — compliance clerk who buys tools; blocks without alternatives; never tests the abuse
paths that matter.
**Works with** — backend, SRE, privacy, legal, external testers.
**Hire signal** — can threat-model a feature in fifteen minutes; distinguishes a finding from a
risk; has handled a real incident.
**Growth** — AppSec engineer → security lead → CISO (fractional or full).

### C10 · QA / test engineer

**Mission** — Make failure visible before a user finds it, at a cost the product can carry.
**Accountable for** — D5 D6
**Decides** — test strategy and depth per risk area, automation boundaries, release readiness
evidence. **Consults** on requirements testability.
**Core skills** — risk-based test design; exploratory testing with charters; test automation at the
right layer; flaky-test diagnosis; API and contract testing; device and network matrices; test data
management without production PII; accessibility and performance test literacy; defect triage and
severity; release verification; regression suite economics.
**Judgement** — knowing what not to automate; distinguishing a defect from a design decision;
resisting a green suite that tests nothing that matters.
**Depth ladder** — L1 writes and runs tests · L2 owns strategy for a product area · L3 builds the
quality system and its metrics · L4 changes how the organisation defines "ready".
**Artefacts** — test plan, charters, automation suite, defect log, release evidence, coverage map.
**Fails as** — gatekeeper by checklist; automates the easy; signs off on unverified claims.
**Works with** — engineers, product, design, SRE.
**Hire signal** — finds a real bug in your product during the interview; can explain a test they
deleted and why; talks about risk, not coverage percentage.
**Growth** — test engineer → QA lead → quality architect or engineering manager.

### C11 · Performance engineer

**Mission** — Keep the product inside its latency and cost budgets as it grows.
**Accountable for** — T7 T12
**Decides** — budgets, profiling priorities, caching strategy, capacity thresholds.
**Consults** on architecture and frontend rendering.
**Core skills** — profiling (CPU, memory, allocation, I/O); load and soak testing; queueing theory
intuition; database query plans and indexing; caching layers and invalidation; CDN behaviour; Core
Web Vitals on real devices; cost-per-request modelling; capacity planning; regression detection in
CI.
**Judgement** — when optimisation is premature and when it is already too late; knowing that a
p95 regression on a mid-range phone costs more users than a server-side millisecond.
**Depth ladder** — L1 profiles and fixes hotspots · L2 owns budgets and their enforcement ·
L3 designs for capacity and cost at 10× · L4 sets performance economics for the organisation.
**Artefacts** — budget table, load test results, bottleneck ranking, cost model.
**Fails as** — optimises benchmarks nobody experiences; ignores client-side cost entirely.
**Works with** — frontend, backend, SRE, data.
**Hire signal** — reads a flame graph aloud; has a story of a 10× improvement with a number
attached.
**Growth** — performance engineer → platform lead → architect.

### C12 · Embedded / systems engineer

**Mission** — Make software that behaves correctly when it cannot be restarted, patched easily, or
observed.
**Accountable for** — T1 T8 T9
**Decides** — runtime and memory strategy, update mechanism, hardware abstraction, watchdog design.
**Consults** on certification, safety analysis, manufacturing.
**Core skills** — C/C++ or Rust on constrained targets; memory and timing determinism; interrupts
and concurrency without an OS safety net; communication buses; power budgeting; bootloaders and
secure update; A/B partitions and rollback; watchdog and fail-safe design; hardware-in-the-loop
testing; trace and debug tooling; long-term support and versioning.
**Judgement** — safety margins over cleverness; when a device must fail safe versus fail
operational; how an unpatchable fleet changes every decision.
**Depth ladder** — L1 writes device logic · L2 owns a product's firmware and update path ·
L3 designs for certification and field failure · L4 sets the platform used across a device family
for a decade.
**Artefacts** — firmware, update and rollback plan, fault-injection results, support commitment,
traceability records.
**Fails as** — ships an unrecoverable update; no field telemetry; assumes connectivity.
**Works with** — hardware, QA, safety/regulatory, platform.
**Hire signal** — can explain what happens on power loss mid-write; has debugged a field failure
without a debugger.
**Growth** — firmware engineer → embedded lead → systems architect.
