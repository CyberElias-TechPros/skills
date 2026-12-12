# Is there a "full standard" for app planning?

Short answer: **no single one exists, and the phrase is doing two different jobs.**

There are three things people mean by "standard", and only two of them are real:

| Meaning | Exists? | Examples |
| --- | --- | --- |
| **A certifiable standard** — an auditor can test you against it and issue a certificate | Yes, but for *disciplines inside* app planning, never for app planning as a whole | ISO/IEC 27001 (security), ISO/IEC 20000-1 (service management), ISO 22301 (continuity), ISO/IEC 42001 (AI), SOC 2, PCI DSS, WCAG 2.2 / EN 301 549 |
| **A consensus body of knowledge** — a published, maintained, referenced reference model | Yes, several, all partial | ISO/IEC/IEEE 12207 (lifecycle), ISO/IEC/IEEE 29148 (requirements), ISO/IEC 25010 (quality), IIBA BABOK, PMI PMBOK, ITIL 4 |
| **A single "app planning standard"** that covers vision, pricing, users, architecture, launch, growth and operations end to end | **No.** Nothing of the kind exists | — |

So the `app-planning` skill is a **body of knowledge** in the same category as BABOK or 12207 — a synthesis and an index. It is not, and cannot honestly claim to be, a standard you can be certified against. Anyone who says otherwise is either selling something or has confused a lifecycle model with a plan.

**Beware invented standards.** Vendors routinely cite "the ISO Mobile App Development Lifecycle (MADLC)" or "the IEEE Mobile Application Development Framework (MADF)". Neither exists. If a proposal or a course cites them, the rest of the document deserves scrutiny.

---

## The standards that actually govern each domain

Editions are current at the time of writing; confirm before relying on any of them normatively.

| Domain | Primary normative reference | What it adds beyond the checklist | Auditable |
| --- | --- | --- | --- |
| 1. Vision & strategy | None. Practice: Business Model Canvas, Jobs-to-be-Done, Lean Startup, *Good Strategy / Bad Strategy* | A discipline for choosing what *not* to do, and for stating a diagnosis rather than a goal | No |
| 2. Users & research | ISO 9241-210 (human-centred design), ISO 20252 (market research), ICC/ESOMAR code | Process requirements for research quality, consent and reporting; avoids biased evidence | Partly (20252 for research providers) |
| 3. Business & finance | Local GAAP / IFRS for SMEs; IFRS 15 / ASC 606 (subscription revenue recognition) | When revenue may be recognised — a real constraint on subscription and prepaid models | Yes, via audit |
| 4. Features & requirements | ISO/IEC/IEEE 29148:2018; ISO/IEC 25010:2023 (quality model); BABOK v3 | Normative quality tests for a requirement: unambiguous, complete, consistent, verifiable, feasible, traceable. 25010 gives the 9 quality characteristics and 40 sub-characteristics used for NFRs | Reference model, not certifiable |
| 5. Experience & design | ISO 9241-110/171; WCAG 2.2 AA; EN 301 549; Apple HIG; Material 3 | Legally binding accessibility in the EU via the European Accessibility Act; platform review criteria that gate distribution | **Yes** — WCAG/EN 301 549 are enforceable |
| 6. Data & content | ISO/IEC 25012 & ISO 8000 (data quality); GDPR Art. 30 (ROPA); schema.org | Data-quality dimensions (accuracy, completeness, consistency, timeliness) as measurable criteria | ROPA is auditable; 25012 is a model |
| 7. Technology | ISO/IEC/IEEE 42010 (architecture description); C4 / arc42; AWS Well-Architected; Google SRE (SLOs, error budgets); DORA metrics | A shared notation for architecture, plus quantitative reliability and delivery targets instead of adjectives | WAF reviews only; 42010 is descriptive |
| 8. Security, privacy & legal | ISO/IEC 27001/27002, 27701, 27017/27018; NIST CSF 2.0; NIST SSDF (SP 800-218); OWASP ASVS & Top 10; PCI DSS 4.0; SOC 2 TSC; GDPR / UK GDPR / NDPA 2023; ISO 31000 (risk); ISO 27035 (incidents); ISO 27036 (suppliers) | Defined control sets, evidence requirements, incident handling and supplier due diligence — the whole "prove it" layer | **Yes** |
| 9. Automation & integrations | ISO 20000 (change/incident), ITIL 4; RFC 5321/7208/8058 (email, SPF/DKIM/DMARC, one-click unsubscribe); RFC 6749 (OAuth 2.0); RFC 5545 (iCalendar); ISO 8601 (date/time) | Interoperability guarantees, and the specific mechanics that make email and calendar sync work rather than approximately work | Protocols are testable |
| 10. Testing & release | ISO/IEC/IEEE 29119 (testing); ISO/IEC 25040 (evaluation); ISO 22301 (continuity); semantic versioning; store review guidelines | Test process, evaluation criteria, continuity requirements, and the distribution rules that can reject you | 29119 is a reference model; store rules are enforced |
| 11. Marketing & growth | No standard for growth. ISO 10002 (complaints handling), ISO 20252 (research), ePrivacy/consent frameworks for tracking | Consent lawfulness, complaint handling, research validity | Consent and complaints are auditable |
| 12. Operations & evolution | ISO/IEC 20000-1; ITIL 4; ISO 10002; ISO 22301; ISO 30401 (knowledge) | Certifiable service-management and continuity practice: SLAs, change control, incident and problem management | **Yes** (20000-1, 22301) |
| A. AI features | ISO/IEC 42001 (AI management system), ISO/IEC 23894, ISO/IEC 25059; NIST AI RMF; EU AI Act; OWASP LLM Top 10; MITRE ATLAS | Governance, risk classification, transparency duties, evaluation and adversarial-testing method | **Yes** (42001; AI Act is law) |
| B. Marketplace | EU DSA and P2B Regulation; FATF KYC/AML; marketplace-facilitator tax rules; consumer law | Platform duties: notice-and-action, transparency, trader traceability, dispute rights | Yes, as law |
| C. B2B / enterprise | SOC 2, ISO 27001/27701, CSA STAR/CAIQ; SAML 2.0, OIDC, SCIM 2.0 | The evidence pack a buyer's security team will demand, and the identity standards they require | **Yes** |
| D. Regulated data | HIPAA / HITRUST; GDPR Art. 9; ISO 13485 + IEC 62304 (medical software); PCI DSS; COPPA; FERPA | Sector obligations that override product preferences, including software lifecycle duties for medical devices | **Yes** |
| E. Offline-first | ISO 25010 reliability/availability; CRDT and operational-transform literature; RFC 9111 (caching) | Formal conflict-resolution models so sync is designed rather than improvised | No |
| F. Hardware / IoT | IEC 62368 (safety), CE/FCC, RoHS/WEEE; ISO 13485 where medical | Conformity and marking obligations before sale | **Yes** |
| G. Developer platform | OpenAPI 3.1; OAuth 2.1; RFC 9457 (problem details); semantic versioning; OWASP API Security Top 10 | Contract-first API design and a defensible deprecation policy | Contract tests, not certificates |

---

## What actually binds a small team

Compliance spend is not the same as planning quality. For most apps of 1–10 people, the binding set is small:

1. **Store policy** — Apple App Review Guidelines, Google Play policy. Non-negotiable; gates distribution.
2. **Accessibility** — WCAG 2.2 AA, and in the EU the European Accessibility Act. Legally enforceable for consumer products.
3. **Privacy law for your markets** — GDPR/UK GDPR, NDPA 2023 and NDPC registration in Nigeria, US state laws. Notice, lawful basis, DSARs, deletion.
4. **Payment rules** — PCI DSS scope reduction by using a hosted checkout; KYC for payouts if you hold other people's money.
5. **One security baseline** — OWASP ASVS level 1 alongside NIST SSDF practices is enough to be serious without an audit.

Everything else — 27001, SOC 2, 20000-1, 22301, 42001 — is a **sales or procurement requirement**, and you should buy them only when a named customer demands them. Certifying early is one of the most common ways small teams convert runway into slides.

## What no standard covers

Even the union of every standard above leaves these uncovered, because they are judgement, not conformance:

- Whether the thing should exist at all, and whether anyone will pay — product-market fit has no standard because it has no reliable predictors.
- Pricing, positioning, timing and luck.
- Craft: whether the copy is clear, the motion feels right, the onboarding respects the user.
- Organisational reality: who has authority, who is afraid, what the founder will not hear.
- Which of 178 items are load-bearing for *this* product. That is the actual planning skill, and no document can supply it.

## How to use this honestly

- Say **"aligned with ISO/IEC 29148"**, never **"29148 compliant"**, unless an assessor has said so.
- Use 25010 as a completeness check on non-functional requirements — it is the best available list of qualities people forget (recoverability, installability, non-repudiation, inclusivity, self-descriptiveness).
- Use the 29148 four tests on every requirement: unambiguous, verifiable, feasible, traceable. That single habit outperforms any template.
- Map, do not merge. Each standard owns a slice; the playbook is the index into the slices, not a replacement for them.
