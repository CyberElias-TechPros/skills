# Specialist checklists

Eight verification passes, one per discipline. These are **not** a second framework — every line
maps to an area in `MASTER.md`. They exist so a specialist can verify their own domain without
walking all 72 areas.

Each item is binary. If it cannot be answered yes or no, it is not a checklist item.

Format: `- [ ] item — evidence — area`

---

## 1. Product and design

- [ ] Primary segment and excluded group are defined and used to reject at least one request — brief — S3, P1
- [ ] Core loop has a named activation event and a return trigger — journey map — P2
- [ ] Feature inventory tags every item MVP / next / later / never — inventory — P3
- [ ] The invisible 30% is scoped: signup, billing, admin, legal pages, export, deletion, errors — inventory — P3
- [ ] Every lifecycle has a state diagram (subscription, order, booking, invite) — diagram — P4
- [ ] Every screen has loading, empty, error, offline and success states designed — state inventory — P7
- [ ] Microcopy is written by a human, in plain language, with no placeholder text — prototype — P7
- [ ] Components in code match the design source; tokens are shared — repo — P8
- [ ] Contrast ratios measured, not eyeballed; touch targets ≥ 44px — audit — P9
- [ ] Keyboard-only and screen-reader passes completed on the core loop — test notes — P9
- [ ] At least one assistive-technology user has tested the core loop — session notes — P9
- [ ] Cancellation is as easy as signup — walkthrough — R7
- [ ] Every default setting has been reviewed for user benefit, not company benefit — review — R7
- [ ] No screen demands a permission before explaining why — walkthrough — P7
- [ ] First-run experience tested with five real users from the target segment — notes — P2

## 2. Engineering

- [ ] Context and container diagrams exist and are current — repo docs — T2
- [ ] Every irreversible choice has an ADR with rejected options — register — T11
- [ ] One deploy path from clean clone to production, no manual steps — pipeline — T6
- [ ] Rollback rehearsed, including data migration reversal — drill log — D6
- [ ] Feature flags have owners and expiry dates — flag inventory — D6
- [ ] Critical paths covered by end-to-end tests — CI — D5
- [ ] Authorisation tested per role and per object, not just per route — test suite — T5
- [ ] Rate limits and quotas exist on every write path and every costly read — config — R1
- [ ] Idempotency on payments, webhooks and retries — code review — T4
- [ ] Timeouts, backoff with jitter and circuit breakers on every external call — code review — T8
- [ ] Offline and slow-network behaviour tested, including mid-write disconnection — test log — T8
- [ ] Latency budget met on the slowest supported device and network — measurement — T7
- [ ] SBOM produced per release; dependency and secret scanning in CI — pipeline — T9
- [ ] Secrets in a manager, never in the client or the repository — audit — R1
- [ ] Backup restored and timed against RTO/RPO — drill log — R9
- [ ] Error tracking captures stack, user impact and release version — dashboard — O1
- [ ] AI features: eval set in CI, fallback provider, token budget — pipeline — T13

## 3. Data

- [ ] Entity model and data dictionary exist, with classification per field — docs — T3
- [ ] Every field has an owner and a retention period — inventory — R2
- [ ] Deletion traced through primary store, replicas, backups, analytics and vendors — test — R2
- [ ] Export produces a usable file, and a round trip loses nothing — test — T10
- [ ] Import from at least one incumbent is supported or deliberately refused — spec — T10
- [ ] Metric definitions are single-sourced; two people compute the same number — spec — R8
- [ ] Analytics events verified in staging against expected counts — test — P12
- [ ] Identity stitching and deduplication rules documented — docs — P12
- [ ] Data quality checks run on the pipeline, not on trust — monitoring — R8
- [ ] Test and staging environments contain no production personal data — inspection — D5
- [ ] Lineage documented for anything feeding a decision or a dashboard — docs — R8
- [ ] Retention is enforced by a job, not by intention — config — R2

## 4. Security and privacy

- [ ] Threat model covers assets, actors, entry points and business-logic abuse — document — R1
- [ ] ASVS level chosen and evidenced — assessment — R1
- [ ] MFA available to users and mandatory for staff — config — R1
- [ ] Object-level authorisation tested with two tenants and two roles — tests — T5
- [ ] Password/credential recovery path rehearsed, including lost second factor — drill — T5
- [ ] Encryption in transit and at rest; key rotation defined — architecture — R1
- [ ] Privileged actions produce an audit log with actor, time and object — config — R8
- [ ] Bot, enumeration and scraping defences on public surfaces — config — R6
- [ ] Fraud controls on payments, trials, referrals and messaging costs — config — R6
- [ ] Data inventory complete with lawful basis per purpose — ROPA — R2
- [ ] Privacy notice matches actual practice, including every tracker — review — R2
- [ ] Consent captured and honoured; analytics respects it — test — R2
- [ ] DSAR and deletion demonstrated end to end within the stated SLA — test — R2
- [ ] Subprocessor list published; DPAs signed; transfers mapped — register — R2
- [ ] Incident plan names an incident commander and notification deadlines — plan — R9
- [ ] Vulnerability disclosure route published — page — R11

## 5. Legal and compliance

- [ ] Entity exists and owns the IP; contractor assignments signed — register — R3
- [ ] Trademark clearance done before public use of the name — search report — R5
- [ ] Terms, acceptable use, refund and cancellation policy published and consistent with the product — review — R3
- [ ] Regime register complete for every launch market — register — R4
- [ ] Licensing or partner authorisation in place where the activity requires it — certificate — R4
- [ ] Age assurance or exclusion implemented if minors are plausible — test — R10
- [ ] Accessibility statement published where law requires it — page — P9
- [ ] Open-source licence obligations met; attribution in place — inventory — R5
- [ ] Store declarations accurate: privacy labels, data safety, tracking permission — submission — D7
- [ ] Tax registration and filing position confirmed per market — advice — O5
- [ ] Insurance in place before revenue — policy — R11
- [ ] Retention duties reconciled with deletion promises — reconciliation — R2, O13
- [ ] Statutory records producible on request — evidence store — R12

## 6. Business and finance

- [ ] Pricing metric tracks delivered value, and is defensible in one sentence — pricing sheet — S5
- [ ] Unit cost per active user measured, not estimated — cost dashboard — T12
- [ ] Contribution margin positive at target scale, or a dated path to it — model — S6
- [ ] CAC ceiling defined per channel, with stop rules — plan — D9
- [ ] Payback period and LTV assumptions written with sources — model — S6
- [ ] Free tier's purpose stated, and its abuse cost bounded — doc — S5
- [ ] Refund, chargeback and dispute handling assigned to a person — register — O5
- [ ] Dunning and involuntary churn recovery configured — config — O5
- [ ] Store commission and payout lag reflected in cash flow — model — S6
- [ ] FX exposure and price-localisation approach chosen — doc — S6
- [ ] Three scenarios with the five variables that move them — model — S6
- [ ] Runway in months, with the action at month N — doc — S6
- [ ] Budget alerts at 50/80/100% on every variable-cost service — config — T12

## 7. Delivery and QA

- [ ] Every area has a named owner and a decision right — ownership table — D1
- [ ] Definition of done includes accessibility, instrumentation and error states — doc — D2
- [ ] Critical path includes external approvals with confirmed lead times — plan — D3
- [ ] Buffer exists, proportional to the number of approvals — plan — D3
- [ ] Test matrix derived from real user analytics, not from convenience — doc — D5
- [ ] Manual regression charters exist for what automation cannot reach — doc — D5
- [ ] Flaky tests tracked and quarantined, with an owner — CI report — D5
- [ ] Staged rollout configured; kill switch tested — config — D6
- [ ] Store submission package complete, with demo account and review notes — package — D7
- [ ] Signing keys and developer accounts owned by the organisation, 2FA enabled — audit — D7
- [ ] Real-money purchase tested end to end, including refund — test record — O5
- [ ] Support rota staffed for launch week — rota — D11
- [ ] Rollback owner named in the go/no-go record — record — D8

## 8. Operations

- [ ] SLOs defined and measured; error budget visible — dashboard — O1
- [ ] Every alert links to a runbook and routes to a person — config — O1
- [ ] On-call rota exists and has been used at least once — rota — O3
- [ ] Severity definitions and comms templates approved — doc — O3
- [ ] Postmortems produce dated, owned actions — log — O3
- [ ] Help centre covers the top twenty questions and is searchable — site — D11
- [ ] Support themes feed the roadmap monthly — review — O2
- [ ] Metrics review produces decisions, not just charts — minutes — O4
- [ ] Churn reasons coded, not guessed — log — O4
- [ ] Dependency patch cadence meets the severity SLA — report — O6
- [ ] Platform deprecations tracked with dates (OS, API, target level) — register — O6
- [ ] Compliance calendar current; no expired obligation — calendar — O8
- [ ] Vendor renewals in the calendar with cancellation notice dates — register — O11
- [ ] Credentials recoverable without the primary holder — drill — O12
- [ ] Wind-down plan written and reviewed, even if never used — plan — O13
