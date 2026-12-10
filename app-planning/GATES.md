# Stage gates

Seven gates. Each is a **decision with evidence**, not a milestone with a date. A gate can pass,
pass with conditions, or fail — and failing early is the cheapest outcome the system can produce.

## Gate discipline

- **No gate is passed by date.** If the date arrives first, the gate has failed.
- **Evidence must be linkable.** "We discussed it" is not evidence; a document, a test result, a
  signed contract or a measured number is.
- **Unknown is allowed; undated unknown is not.** An open question with an owner and a deadline
  can pass a gate. The same question with nobody looking cannot.
- **Self-signing is only permitted at G0–G2.** G3 onward needs someone who did not build it.
- **A passed gate is not a permanent state.** If an assumption behind it is later falsified,
  the gate is reopened.
- **Conditions expire.** "Pass with conditions" carries a date; unmet conditions reopen the gate.

---

## G0 · Worth investigating

**Question:** is this a problem worth spending anything on?

| Required | Evidence |
| --- | --- |
| Problem | Theme table from 8–15 problem interviews, with frequencies (S2) |
| Alternatives | Named substitutes and their documented shortcomings (S2, S4) |
| Segment | One primary segment, sharply defined, with excluded groups (S3) |
| Signal | At least one behavioural demand signal — not an opinion (S3) |
| Honesty | Pre-mortem and top-five assumptions with kill criteria (S10) |

**Reviewer asks:** Whose problem is this, in their words? What did they do last week instead? What
would make you stop?

**Fails if:** the problem is admired but not acted on, the segment cannot be reached, or every
assumption is untested and untestable.

**Cost of passing:** days. **Cost of failing here:** nothing. **Cost of skipping to G1:** months.

---

## G1 · Viable

**Question:** can this be built, sold and sustained by this team, in this market, with this money?

| Required | Evidence |
| --- | --- |
| Model | Pricing metric, packaging and free-tier purpose (S5) |
| Economics | Unit cost per active user, contribution margin, CAC ceiling, payback (S6) |
| Intent | Willingness-to-pay signal from a real buyer, per tier (S5) |
| Feasibility | Capability map with build/buy/partner per component (S7) |
| Constraints | Applicable regimes identified per market (R4), with counsel input where required |
| Approvals | Long-lead external approvals named with confirmed durations (D3) |
| Thesis | North-star metric and kill thresholds (S8) |

**Reviewer asks:** what does one user cost to serve, and what are they worth? Which approval could
delay launch by a month? What is the first thing you would cut?

**Fails if:** unit cost exceeds price at plausible scale, a required licence is unlikely, or the
plan depends on an approval nobody has applied for.

**Exit artefacts:** App Profile v2, financial model, regime register, capability table.

---

## G2 · Specified

**Question:** does everyone know exactly what is being built, and what "done" means?

| Required | Evidence |
| --- | --- |
| Scope | Feature inventory tagged, MVP defined as a complete loop, invisible 30% included (P3) |
| Requirements | Acceptance criteria per story; state machines per lifecycle (P4) |
| Quality | NFR table with numbers, measurement and owner (P5) |
| Experience | Screen inventory, states designed, accessibility target set (P6–P9) |
| Data | ERD, data dictionary, classification, retention (T3, R2) |
| Architecture | Context and container views, irreversible decisions recorded as ADRs (T2, T11) |
| Unknowns | Risk list with owners; spikes scheduled for anything unresolved (S10) |
| Plan | Critical path, milestones, buffer (D3) |

**Reviewer asks:** show me the flow for the least happy user. Which decision here would cost the
most to reverse? Where is the requirement that cannot be tested?

**Fails if:** the MVP cannot be described end to end in one sitting, or a lifecycle has no state
model, or NFRs are adjectives.

---

## G3 · Buildable

**Question:** are the foundations settled enough that building will not be wasted?

| Required | Evidence |
| --- | --- |
| Irreversibles | Platform, data model, tenancy, identity, pricing metric — each decided and recorded (T1, T3, T5, S5) |
| Risk retired | The riskiest technical unknown spiked and the result written down (S7, T2) |
| Security | Threat model complete, controls chosen, ASVS level set (R1) |
| Privacy | Data inventory, lawful basis, notice drafted, deletion path designed (R2) |
| Legal | Entity, assignments, terms drafted (R3) |
| Dependencies | Vendor register with contracts, DPAs and exit clauses (D4, O11) |
| Team | Every area has a named owner and a decision right (D1) |
| Cost | Unit-cost model with alerts and ceilings (T12) |

**Fails if:** a spike is still open on something architectural, a vendor contract has no exit
clause, or an area has no owner.

**This is the last cheap place to stop.** After G3, reversal costs multiply.

---

## G4 · Assured

**Question:** does it work, safely, for the people it claims to serve?

| Required | Evidence |
| --- | --- |
| Critical paths | End-to-end tests green: signup, core action, pay, cancel, export, delete (D5) |
| Real devices | Device and network matrix tested, including slow and offline (D5, T8) |
| Accessibility | Automated scan, manual keyboard/screen-reader pass, AT user test (P9) |
| Security | Authorisation tests per role and object; dependency and secret scanning clean; pen test or structured self-assessment (R1, T9) |
| Performance | Load test at 3–5× expected peak with the failure point identified (T7) |
| Recovery | Backup restored and timed against RTO/RPO (R9) |
| Privacy | DSAR and deletion demonstrated end to end (R2) |
| AI (if any) | Eval scores against thresholds; guardrails and fallback proven (T13) |
| Data | Migration rehearsed with reconciliation (O10) |

**Reviewer asks:** show me the evidence, not the plan. What happens if the network drops mid-payment?
Who is paged, and what do they read first?

**Fails if:** any critical path is untested, no restore has ever been performed, or a critical
security finding is open.

---

## G5 · Launch-ready

**Question:** can we put this in front of strangers, and survive the first week?

| Required | Evidence |
| --- | --- |
| Distribution | Store or web submission complete: listing, declarations, review notes, demo account, signing keys escrowed (D7) |
| Support | Channels live, top-20 help content, escalation tested, rota staffed (D11) |
| Operations | Monitoring, SLOs and alerts routed to a person; status page live (O1) |
| Incident | Severity matrix, comms templates, notification duties known (R9, O3) |
| Money | A real transaction completed; refund and dunning paths exercised (O5) |
| Instrumentation | Core funnel verified, dashboard live before traffic (P12, O4) |
| Decision | Go/no-go review recorded, with a named rollback owner and a written trigger (D8) |
| Compliance | Regime register complete, policies published, accessibility statement live (R4, R12) |

**Fails if:** the purchase path has not been tested with real money, nobody is empowered to abort,
or the first week has no support cover.

---

## G6 · Operating

**Question:** is the product healthy, and does the business still make sense?

Reviewed monthly for the first quarter, then quarterly.

| Required | Evidence |
| --- | --- |
| Reliability | SLO attainment vs error budget (O1) |
| Activation | Funnel to activation, target vs actual (D10) |
| Retention | Cohort curves by acquisition channel (O4) |
| Economics | Contribution margin per user, CAC vs LTV, payback (S6, O5) |
| Support | Volume, themes, cost per ticket (O2, D11) |
| Incidents | Count, severity, recurrence, closed actions (O3) |
| Compliance | Calendar current, no expired obligations (O8, R12) |
| Debt | Debt register trend and repayment budget (O6) |

**Fails if:** retention is flat below threshold with no lever left, or contribution margin is
negative with no credible path.

---

## G7 · Evolving or retiring

**Question:** does this continue, change shape, transfer, or stop deliberately?

| Path | Evidence required |
| --- | --- |
| Continue | Roadmap with kill criteria per bet; experiment log including failures (O7) |
| Pivot | Assumption register closure showing what was falsified; re-entry at G0 or G1 |
| Transfer | Handover pack, credential transfer, documentation tested on a stranger (D12, O12) |
| Wind down | Notice period, export window, refunds, deletion certification, delisting, retention conflicts resolved (O13) |

A retirement plan is required at G5, not at the point of failure. Writing it while calm is the
difference between an ending and an abandonment.

---

## Readiness assessment without false precision

Do not score gates out of 100. Weighted scores invite arguments about weights while the evidence
goes unread.

Instead, classify each required item for the gate in question:

| State | Meaning | Gate effect |
| --- | --- | --- |
| **E** | Evidenced — artefact exists and can be inspected | Passes |
| **D** | Decided — decision recorded, implementation not yet verified | Passes G0–G3 only |
| **O** | Open with owner and date | Passes only if non-critical |
| **X** | Absent, or the answer is "not applicable" without a named reason | Blocks |

A gate passes when no item is **X** and no **O** item is on the critical path. That is a rule, not
a score, and it cannot be negotiated in a meeting.

## Waivers

A waiver is a decision to proceed with a known gap. It must record: the gap, why proceeding is
worth the risk, the compensating control, who owns the risk, and the date by which it closes.
Waivers are reviewed at the next gate. A waiver without a compensating control is a failure.
