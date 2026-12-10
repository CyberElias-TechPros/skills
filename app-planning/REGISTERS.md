# Registers and decision records

Documents describe intentions; registers hold state. A plan that lives only in prose cannot be
queried, and therefore cannot be audited — by a new hire, a buyer's security team, or your own
memory in eight months.

Ten registers, one identity scheme, one traceability chain.

## ID scheme

`ASM-###` assumption · `DEC-###` decision · `REQ-###` requirement · `RSK-###` risk ·
`DEP-###` dependency · `VEN-###` vendor · `DAT-###` data category · `CTL-###` control ·
`CHG-###` change · `INC-###` incident

Numbers are never reused. A withdrawn item keeps its ID and gains a status. Area references
(`S1`, `T5`, `R2` …) come from `MASTER.md` and are mandatory on every row — an item that belongs
to no area means either the item is noise or the framework needs a new area.

## The chain

```
ASM (we believe)  →  DEC (we chose)  →  REQ (therefore it must)  →  test/evidence
                                                  ↓
                                              CTL (we control it)  →  gate
RSK (it could fail) ─────────────────────────────┘
```

Every gate asks one question of this chain: **can you show me the row?**

## 1. Assumption register

The most valuable register, and the one most often skipped.

| Field | Notes |
| --- | --- |
| ID, area | `ASM-001`, `S6` |
| Assumption | One falsifiable sentence, not a topic |
| If wrong | The specific consequence — which plan, price or feature collapses |
| Confidence | Low / medium / high, with a reason |
| Test | The cheapest experiment that could falsify it |
| Cost and deadline | Money, time, and the date it must be resolved by |
| Kill criterion | The result that ends or reroutes the plan |
| Status | Untested / testing / held / falsified / retired |

**Rule:** no assumption marked *high impact* may remain *untested* past G1.

## 2. Decision register (with ADR links)

| Field | Notes |
| --- | --- |
| ID, area, date | `DEC-004`, `T1`, 2026-02-11 |
| Decision | Stated in the active voice: "We will use X for Y" |
| Options considered | Named, with the reason each was rejected |
| Reversibility | One-way door / two-way door — the only classification that matters |
| Consequence | What this now forces elsewhere (link the affected areas) |
| Owner, approver | Who decided, who was consulted |
| Revisit trigger | The condition that would reopen it — an event, not a date |
| ADR link | Where the longer reasoning lives, if it needs one |

**Rule:** every irreversible decision has a row **before** the work starts, not after it is
discovered in review.

## 3. Requirement register

| Field | Notes |
| --- | --- |
| ID, area | `REQ-017`, `P4` |
| Statement | One testable requirement, in the user's terms |
| Source | Interview, law, store policy, buyer questionnaire, incident, vendor contract — cite it |
| Obligation | Must / should / may |
| Acceptance criteria | Given / when / then |
| Verification | Test, demonstration, inspection or analysis |
| Linked decision and control | `DEC-###`, `CTL-###` |
| Status | Proposed / accepted / built / verified / retired |

**Rule:** a requirement with no verification method is a preference.

## 4. Risk register

| Field | Notes |
| --- | --- |
| ID, area | `RSK-009`, `R6` |
| Risk | Cause → event → consequence, in that order |
| Likelihood, impact | Qualitative, with the reasoning in one line |
| Detectability | Would you know within a day, a week, or never? |
| Mitigation | Prevent, detect, transfer or accept — and which |
| Owner | A person, never a team |
| Trigger | The observable event that means the risk is materialising |
| Status | Open / mitigating / accepted / closed |

**Rule:** a risk with no trigger is a worry, not a risk.

## 5. Dependency register

| Field | Notes |
| --- | --- |
| ID, area | `DEP-003`, `D3` |
| Dependency | Internal decision, external approval, vendor, platform, person or licence |
| Needed by | Date, and what it blocks |
| Lead time | Confirmed from the source, not estimated |
| Status | Not started / requested / in review / granted / refused |
| Fallback | What you do if it is refused or late |
| Escalation | Who to contact, and at what point |

**Rule:** anything with a lead time longer than two weeks belongs here on day one.

## 6. Vendor register

| Field | Notes |
| --- | --- |
| ID, area | `VEN-002`, `O11` |
| Service and purpose | What breaks if this vendor disappears |
| Cost model | Unit price, committed spend, currency, renewal date, notice period |
| Data | What personal data is shared, where it is stored, DPA reference, subprocessors |
| Security | Questionnaire result, certification, incident history |
| Lock-in | Export format, switching cost, contract exit terms |
| Exit plan | Where the data goes and how long migration takes |
| Owner | A person, plus a deputy |

**Rule:** a vendor that touches personal data without a DPA is a legal incident waiting for a date.

## 7. Data inventory (ROPA-grade)

| Field | Notes |
| --- | --- |
| ID, area | `DAT-004`, `R2` |
| Category | What is collected, at what granularity |
| Subject | User, staff, minor, third party |
| Purpose and lawful basis | One purpose per row, one basis per purpose |
| Source and destination | Where it came from, every system it reaches, including analytics and support |
| Retention | Duration and the mechanism that enforces it |
| Access | Who can see it, and how that is controlled |
| Transfer | Country, mechanism, safeguard |
| Deletion path | Every store that must be cleared, including backups and vendors |

**Rule:** if a field cannot be deleted, it must not be collected.

## 8. Control register

Bridges risk and evidence, and is what an auditor or enterprise buyer actually wants.

| Field | Notes |
| --- | --- |
| ID, area | `CTL-011`, `R1` |
| Control | What is done, by whom, how often |
| Threat or obligation addressed | `RSK-###` or the regulatory citation |
| Evidence | Where the proof lives — logs, tickets, reports, screenshots |
| Test | How you verify it is operating, not just designed |
| Frequency | Continuous, per release, monthly, annual |
| Owner | A person |
| Last verified | A date, or it does not count |

## 9. Change register

Scope and requirement changes are the most common cause of quiet failure.

| Field | Notes |
| --- | --- |
| ID, date, requester | `CHG-006` |
| Change | What is being added, removed or altered |
| Reason | Evidence or request that prompted it |
| Impact | Areas affected (`P3`, `T3`, `S5` …), cost, schedule |
| Decision | Approved / deferred / rejected, with who decided |
| Recorded where | Requirement and decision registers updated |

**Rule:** a change that does not touch the register did not happen; it just added work.

## 10. Incident log

| Field | Notes |
| --- | --- |
| ID, date, severity | `INC-004`, SEV-1/2/3 |
| Summary and systems | What broke, in one line, with the services involved |
| Detection | Alert, customer report, or nobody — and how long until noticed |
| Duration and impact | Minutes, users affected, revenue or data affected |
| Root cause | The mechanism, not the trigger |
| Actions | Dated, owned, with a verification |
| Postmortem link | Where the full write-up lives |

**Rule:** an incident with no closed action is a rehearsal for the next one.

## Cadence

| Register | Updated | Reviewed |
| --- | --- | --- |
| Assumption | When a test resolves | Every gate |
| Decision | When a decision is made | Monthly |
| Requirement | Continuously during build | Each release |
| Risk | When a trigger fires | Every gate |
| Dependency | Weekly | Weekly |
| Vendor | On contract change | Before each renewal |
| Data inventory | On any new data category | Annually and per market |
| Control | When a control changes | Quarterly, with evidence |
| Change | On every accepted change | Monthly |
| Incident | During and after the event | Monthly trend review |

## Machine-readable versions

Blank CSV templates with the field names above live in [`registers/`](registers/). They are
intended to be opened in a spreadsheet, a database or an issue tracker — not read as documents.
Registers are working state; the prose in `MASTER.md` is the reasoning behind them.
