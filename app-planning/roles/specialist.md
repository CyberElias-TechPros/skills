# Roles — specialist and external assurance

Five roles that are usually bought rather than hired, and are almost always bought too late.

**What world-class looks like in this family:** external specialists are engaged for a defined
question with a defined artefact, their findings are acted on with owners and dates, and nobody
confuses an audit with a control.

---

### H1 · Domain subject-matter expert

**Mission** — Supply the knowledge that cannot be inferred from users or competitors: the rules,
constraints and consequences of a professional domain.
**Accountable for** — S2 (domain evidence) R4 (domain obligations) — advisory, not decisive
**Decides** — nothing; validates and corrects. **Consulted** on requirements and acceptance criteria.
**Core skills** — deep domain practice (clinical, legal, accounting, logistics, agricultural,
educational, financial); knowledge of the regulator and its expectations; understanding of how the
work is really done versus how it is documented; ability to distinguish a guideline from a law;
willingness to say "that is not how it works".
**Judgement** — knowing the difference between their own habit and the profession's standard.
**Depth ladder** — L1 answers questions · L2 reviews requirements and content · L3 co-designs with
the team and signs off domain accuracy · L4 is the recognised authority the market trusts.
**Artefacts** — domain requirements, review sign-off, referral rules, terminology glossary.
**Fails as** — designs the product for their own practice; absent at the moments of highest risk.
**Works with** — product, compliance, design.
**Hire signal** — corrects a requirement you thought was obvious, with the citation.
**Engagement** — advisory retainer, not a one-off workshop.

### H2 · Penetration tester *(external)*

**Mission** — Find the exploitable path before an attacker monetises it.
**Accountable for** — R1 (independent verification)
**Decides** — nothing; reports and reproduces.
**Core skills** — web, mobile, API and cloud exploitation; authentication and authorisation bypass;
business-logic abuse (not just technical bugs); privilege escalation; payment manipulation; SSRF,
injection and deserialisation; chained attacks; clear reproduction steps; risk rating with business
context; remediation guidance.
**Judgement** — scope realism; distinguishing a theoretical issue from a practical one; knowing when
a "critical" is meaningless in context.
**Depth ladder** — this role is engaged, not levelled: choose by relevant platform experience and by
whether they write reproducible findings rather than screenshot decks.
**Artefacts** — test report with severity, reproduction, evidence, remediation advice, retest result.
**Fails as** — automated scanner output sold as a manual test.
**Works with** — security engineer, engineering.
**Engagement** — before first revenue if money or sensitive data; annually thereafter; after major
architecture change.

### H3 · Accessibility auditor *(external)*

**Mission** — Establish whether disabled people can actually use the product, with evidence.
**Accountable for** — P9 (independent verification)
**Decides** — conformance findings and severity.
**Core skills** — WCAG 2.2 at criterion level; assistive-technology testing on real platforms;
keyboard and switch navigation; screen-reader interaction patterns; cognitive and low-vision
testing; mobile accessibility APIs; audit sampling that reflects real user journeys; report writing
that a developer can act on.
**Judgement** — the difference between technical conformance and usability; which failures block a
task and which are irritations.
**Artefacts** — audit report per journey, severity, remediation guidance, retest, statement support.
**Fails as** — automated scan report; no disabled testers involved.
**Works with** — accessibility specialist, design, frontend.
**Engagement** — before launch where law applies (European Accessibility Act and equivalents); annual
retest; with every major redesign.

### H4 · Auditor and certification body *(external)*

**Mission** — Provide independent assurance that a control system exists and operates.
**Accountable for** — R11 R12 (assurance evidence)
**Decides** — findings and opinion; **cannot** fix anything.
**Core skills** — the relevant scheme (SOC 2, ISO 27001, ISO 27701, ISO 42001, PCI QSA, HITRUST,
sector schemes); sampling and evidence testing; control design versus operating effectiveness;
scoping; report writing for the intended reader (customer security team, regulator, board).
**Judgement** — knowing that an opinion covers a period and a scope, and nothing more.
**Artefacts** — audit report, findings, management letter, certificate with scope and dates.
**Fails as** — certificate purchased without operating controls behind it.
**Works with** — compliance lead, security, engineering.
**Engagement** — when a named customer or regulator requires it, not before.

### H5 · Fractional executive (CTO, CISO, CPO, CFO)

**Mission** — Supply senior judgement a small team cannot yet afford full time, without taking the
decisions the team must own.
**Accountable for** — the areas their full-time equivalent would own, on a defined cadence
**Decides** — within an explicit delegation; **must** leave the reasoning behind.
**Core skills** — the depth of their discipline *plus* the ability to work through others, write
decisions down, hire their successor, and say "you should not outsource this judgement".
**Judgement** — knowing which decisions to make, which to coach, and which to refuse.
**Depth ladder** — not levelled by title: assess on whether their last engagement left the team more
capable or more dependent.
**Artefacts** — decision records, hiring plans, architecture reviews, board reporting.
**Fails as** — becomes permanent, invisible dependency; makes decisions with no written rationale.
**Works with** — founder and the leads who will inherit the role.
**Engagement** — two days a week with a written exit condition: what the full-time hire looks like.

---

## External roles you will also need, and when

| Role | Trigger | Typical artefact |
| --- | --- | --- |
| Solicitor or specialist counsel | New market, regulated activity, fundraise, contract above a threshold | Opinion, contract, launch review |
| Accountant or tax adviser | First revenue, first international sale, first employee | Filings, tax position memo |
| Insurance broker | Before revenue, or before handling third-party money | Policy schedule, coverage gap note |
| Recruiter (technical) | Third engineering hire onward | Shortlist, assessment design |
| Translation vendor | Second locale | Translated content, QA report |
| Payment provider risk team | Before enabling payouts | Underwriting decision, reserve terms |
| Store review contact / appeal route | First submission | Rejection reason, appeal |
| Data protection authority | Breach or high-risk processing | Notification, correspondence |
| Notified body (medical/industrial) | Certification path | Certificate, audit findings |
| Market research panel | When interviews cannot reach the segment | Recruited sample, transcripts |

**Rule for all external roles:** define the question, the artefact, the decision it informs and who
receives it — before you engage. An audit with no decision attached is a purchase, not assurance.
