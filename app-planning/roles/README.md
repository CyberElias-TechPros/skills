# Roles and competencies

Fifty-three roles across eight families, each with the skills that actually constitute competence,
a four-level depth ladder, and the failure mode that role exhibits when it is done badly.

**A role is not a job title.** A role is a bundle of accountabilities. In a team of three, each
person holds six or seven roles; in a team of sixty, several people hold one. What must never
change is that **every role has a named person covering it**, even when that person is stretched,
and that the stretch is recorded as a risk.

| Family | File | Roles |
| --- | --- | --- |
| Direction and product | [`direction-product.md`](direction-product.md) | A1–A8 |
| Design | [`design.md`](design.md) | B1–B6 |
| Engineering | [`engineering.md`](engineering.md) | C1–C12 |
| Trust, legal and compliance | [`trust-legal.md`](trust-legal.md) | L1–L7 |
| Delivery, operations and support | [`delivery-ops.md`](delivery-ops.md) | E1–E6 |
| Commercial and data | [`commercial-data.md`](commercial-data.md) | F1–F6, G1–G3 |
| Specialist and external assurance | [`specialist.md`](specialist.md) | H1–H5 |

Role IDs never collide with area IDs (`S/P/T/R/D/O` in `MASTER.md`).

---

## Competency levels

Four levels, with behavioural anchors. "World-class" means L4 **plus judgement plus the ability to
teach it** — not seniority by tenure.

| Level | Name | Anchors |
| --- | --- | --- |
| **L1** | Practising | Completes defined work to a stated standard with review. Knows the tools. Asks good questions. |
| **L2** | Independent | Owns a surface or domain end to end. Sets their own acceptance criteria. Explains trade-offs without prompting. Their work needs no correction, only review. |
| **L3** | Leading | Sets the standard others work to. Anticipates failure modes across systems and people. Makes decisions that survive a year. Develops others. |
| **L4** | Defining | Changes how the organisation works. Right more often than chance under uncertainty. Can defend the choice to a regulator, a board or a hostile customer. Leaves behind something that runs without them. |

**Assessment rule:** a level is claimed with **evidence**, not years. "Show me the artefact" is the
whole interview.

---

## The accountability rule

Every one of the 72 areas in [`MASTER.md`](../MASTER.md) has exactly one accountable role. The full
matrix is generated in [`ownership.md`](ownership.md), with a machine-readable version at
[`ownership.csv`](ownership.csv).

- **One name per area.** Shared accountability is no accountability.
- **Accountable ≠ does the work.** The accountant can be a contractor; the accountability cannot.
- **Consulted is explicit.** Everyone else is informed, not consulted.
- **An unstaffed role is a named risk**, not a silent gap: the covering person, the hours they can
  realistically give it, and the decision that will be slower as a result.

Twenty-nine roles hold direct accountability. The other twenty-four are advisory, delivery-supporting
or external **by design** — a researcher who owns a product decision is a researcher who has stopped
researching.

### Ownership substitutions by profile

The matrix assumes a software product with a normal commercial profile. Certain profiles substitute
the accountable role rather than adding a new area:

| Profile | Substitution |
| --- | --- |
| Embedded, firmware or device with no server | T1, T8, T9 → **C12**; O6 gains a field-update owner |
| Regulated medical | R4 stays **L3**, with **L6** as co-signatory on clinical risk; L7 owns the QMS |
| Marketplace | R6 → **L4** with **L5** on fraud; O5 → **F1** with L5 on disputes |
| Enterprise-only, no self-serve | D9 → **F3** rather than F5; F4 becomes accountable for O5 retention |
| Internal tool with no market | S3, S4, S5, S6 → **A1** with F1; D9 is deleted, not deferred |
| Solo founder | All accountability sits with **A1**, with the unstaffed roles listed as dated risks |
| Small team, no specialists | C2, C3, C5, C6, C7, C8, C11 → **C4**, with **C9** and **C10** engaged as fractional cover rather than dropped |

---

## Necessity by stage

● required · ○ when the trigger fires · – not needed (but name who covers it)

| Role | Idea | Validate | Build | Launch | Operate |
| --- | --- | --- | --- | --- | --- |
| A1 Founder / sponsor | ● | ● | ● | ● | ● |
| A2 Product manager | ● | ● | ● | ● | ● |
| A3 Product strategist | ○ | ● | ○ | ○ | ○ |
| A4 User researcher | ○ | ● | ○ | ○ | ○ |
| A5 Service designer | – | ○ | ○ | ○ | ○ |
| A6 Product analyst | – | ○ | ● | ● | ● |
| A7 Technical writer | – | – | ○ | ● | ● |
| A8 Localisation manager | – | – | ○ | ○ | ● |
| B1 UX designer | ○ | ● | ● | ● | ● |
| B2 UI designer | – | ○ | ● | ● | ○ |
| B3 Design system lead | – | – | ○ | ○ | ● |
| B4 Accessibility specialist | – | ○ | ● | ● | ● |
| B5 Content designer | – | ○ | ● | ● | ○ |
| B6 Prototyper | – | ● | ○ | – | – |
| C1 Frontend engineer | – | – | ● | ● | ● |
| C2 Backend engineer | – | – | ● | ● | ● |
| C3 Mobile engineer | – | – | ○ | ○ | ○ |
| C4 Full-stack generalist | ○ | ● | ● | ● | ● |
| C5 Architect | – | ○ | ● | ○ | ○ |
| C6 Data engineer | – | – | ○ | ○ | ● |
| C7 ML / AI engineer | – | ○ | ○ | ○ | ○ |
| C8 Platform / SRE | – | – | ● | ● | ● |
| C9 Security engineer | – | ○ | ● | ● | ● |
| C10 QA / test engineer | – | – | ● | ● | ● |
| C11 Performance engineer | – | – | ○ | ● | ○ |
| C12 Embedded / systems | – | – | ○ | ○ | ○ |
| L1 Privacy lead | – | ○ | ● | ● | ● |
| L2 Product counsel | ○ | ○ | ● | ● | ● |
| L3 Compliance lead | – | ○ | ● | ● | ● |
| L4 Trust and safety lead | – | – | ○ | ○ | ○ |
| L5 Fraud analyst | – | – | – | ○ | ○ |
| L6 Clinical safety officer | – | ○ | ● | ● | ● |
| L7 Quality and regulatory affairs | – | ○ | ● | ● | ● |
| E1 Delivery lead | ○ | ● | ● | ● | ● |
| E2 Project manager | – | ○ | ○ | ● | ○ |
| E3 Support lead | – | ○ | ○ | ● | ● |
| E4 Incident commander | – | – | ○ | ● | ● |
| E5 IT / internal ops | ○ | ● | ● | ● | ● |
| E6 Procurement | – | ○ | ○ | ● | ● |
| F1 Finance lead | ● | ● | ● | ● | ● |
| F2 Pricing analyst | ○ | ● | ○ | ● | ○ |
| F3 Sales lead | – | ○ | – | ○ | ● |
| F4 Customer success | – | – | – | ○ | ● |
| F5 Growth / product marketing | – | ○ | ○ | ● | ● |
| F6 Partnerships | – | – | – | ○ | ○ |
| G1 Data steward | – | – | ○ | ● | ● |
| G2 Data scientist | – | ○ | – | ○ | ○ |
| G3 BI engineer | – | – | ○ | ● | ● |
| H1 Domain expert | ○ | ● | ● | ● | ○ |
| H2 Penetration tester | – | – | ○ | ● | ● |
| H3 Accessibility auditor | – | – | – | ● | ● |
| H4 Auditor / certification | – | – | – | ○ | ○ |
| H5 Fractional executive | ○ | ○ | ○ | ○ | ○ |

---

## Consolidation by team size

| Size | Realistic role coverage | What is genuinely at risk |
| --- | --- | --- |
| **1** | A1, A2, B1, B2, C4, C8, C9, L1, F1, E3 | No independent review; security and privacy are self-assessed; the founder is the only reviewer of their own work |
| **2–5** | + C1/C2 split, C10, B3, A6, E1, G3 | Accessibility and legal become "later"; QA is the same person as the developer |
| **6–20** | + C5, C6, C7, C11, L2, L3, L4, F4, F5, G1, E2 | Coordination cost; specialisms arrive without interfaces; onboarding gaps |
| **20+** | Full catalogue; H5 only where a seat is not yet justified | Governance theatre; roles that exist on the org chart but not in the work |

**The five roles small teams most often skip and most often regret:** C9 (security), L1 (privacy),
B4 (accessibility), C10 (QA), L3 (compliance). Each is cheap to cover at L2 for a few hours a week
and expensive to retrofit after a breach, a complaint or a rejected submission.

---

## Hire, fractional, or buy

| Mode | Use for | Examples |
| --- | --- | --- |
| **Hire** | Compounding judgement, product context, work that learns | A2, B1, C1, C2, C4, E3, F1 (first finance hire) |
| **Fractional** | Senior judgement at low hours, until a seat is justified | F1, L3, C9 (CISO), A3, H5 |
| **External** | A defined question with an independent artefact | H2, H3, H4, translation, specialist counsel, recruiter |

Two rules:

1. **Never outsource accountability** — only artefacts. A penetration test is bought; the decision
   about residual risk is owned.
2. **Never outsource the thing that learns** — research, support themes, incident review and product
   judgement must stay inside, or the organisation stops improving.

---

## Assessing without a résumé

Work samples beat interviews. Keep them short, paid, and representative.

| Role | Sample | What it reveals |
| --- | --- | --- |
| A2 Product manager | Critique a real PRD, then prioritise three requests with stated trade-offs | Whether they can decide and defend |
| B1/B2 Design | Redesign a broken flow, including its failure states | Whether they think in sequences, not screens |
| C1/C2/C4 Engineer | Ship a small real change in the codebase (paid, ≤3 hours) | How they read unfamiliar code, test, and ask |
| C8 SRE | Diagnose a seeded incident in a staging environment | Whether they mitigate before they explain |
| C10 QA | Find defects in a seeded build in 45 minutes | Risk instinct versus checklist |
| A6 Analyst | Trace a number from dashboard to source, and find the definition error | Whether they trust data or verify it |
| L1 Privacy | Given a feature description, produce a data flow and its risks | Whether they look at systems or at templates |
| L3 Compliance | Produce the evidence for one control, cold | Whether the control is real |
| E3 Support | Triage three angry tickets, one of which is a product bug | Judgement and tone under pressure |
| F3 Sales | Run discovery on a scenario where the product is a bad fit | Whether they can disqualify |

**Anti-patterns:** trivia questions with no bearing on the work; whiteboard puzzles; unpaid
speculative work longer than two hours; "culture fit" as a proxy for similarity; and treating a
certification as evidence of judgement.

**Certifications that carry weight** (because a regulator, a customer or a court cares): CIPP/E and
CIPM for privacy vocabulary, CISSP/CISM for enterprise security assurance, OSCP/OSWE for offensive
skill, PCI ISA/QSA for payments, ISO 27001 Lead Auditor, IRCA/ASQ for quality, IEC 62304 and ISO
14971 training for medical software, CPACC/WAS for accessibility, PMP/PRINCE2 where procurement
requires it. **Certifications that are decorative** in most app contexts: generic "agile" and
"scrum master" badges, vendor cloud fundamentals, and any certificate whose exam can be passed
without having shipped anything.

---

## Symptom → missing role

The fastest diagnostic in this repository. If you see the symptom, the missing role is usually the
cause — and hiring for the symptom (another engineer, more process) rarely fixes it.

| Symptom | Usually missing |
| --- | --- |
| Repeated authorisation bugs; "we'll harden later" | C9 Security engineer, and a threat model nobody owns |
| Two dashboards, two answers, endless arguments | G1 Data steward |
| Releases are always a crisis; nobody knows what is deployed | C8 Platform / SRE, and E1 Delivery lead |
| Support themes never change the roadmap | A2 Product manager, or the E3→A2 feedback loop |
| Enterprise deals stall at the security questionnaire | L3 Compliance lead, C9, and an evidence store |
| Accessibility failures found at launch | B4 Accessibility specialist |
| Migrations are terrifying and deferred | C5 Architect |
| Price changes cause churn spikes and support floods | F2 Pricing analyst |
| The same incident happens every quarter | E4 Incident commander |
| Contracts delay deals by weeks; terms contradict the product | L2 Product counsel |
| A deletion request causes panic | L1 Privacy lead |
| Moderation decisions are arbitrary and public | L4 Trust and safety lead |
| Cloud bill surprises at month end | C8 and F1, with T12 unowned |
| Nobody can onboard without the founder | A7 Technical writer and E1 |
| Scope grows every sprint and nothing ships | A2 without decision rights |

---

## What "world-class" means across the whole team

Not a team of L4s. It is:

1. **Every area has a name**, including the boring ones.
2. **Two levels of review** exist for anything irreversible — the person who did it and someone who
   did not.
3. **The team can say no** to the founder, the loudest customer and the biggest prospect, with a
   reason and a record.
4. **Knowledge lives in artefacts**, so a departure is a loss of a person, not a loss of capability.
5. **The judgement is written down**, because a decision without a rationale is a coin flip that
   will be re-flipped by the next person.
