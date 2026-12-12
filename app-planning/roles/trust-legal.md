# Roles — trust, legal and compliance

Seven roles whose job is to make the product survivable. They are the first to be treated as
overhead and the last to be blamed when something goes wrong.

**What world-class looks like in this family:** obligations are known before they are broken,
controls have evidence rather than claims, and the person accountable for risk has the authority to
stop a release.

---

### L1 · Privacy lead / DPO

**Mission** — Make the handling of personal data lawful, proportionate and defensible.
**Accountable for** — R2 R8 (personal data)
**Decides** — lawful basis, retention, minimisation, transfer mechanisms. **Consults** on product
design and analytics; **escalates** to counsel and the founder.
**Core skills** — records of processing (Article 30); lawful-basis analysis and legitimate-interest
assessments; DPIA methodology; consent design and withdrawal; data-subject request operations with
SLAs; retention schedules enforced technically; deletion propagation across backups, logs, analytics
and vendors; processor agreements and subprocessor registers; international transfer mechanisms;
privacy-by-design patterns (pseudonymisation, separation, aggregation); breach response and
notification deadlines; children's data; AI and model-training data questions; regional regimes
(GDPR/UK GDPR, NDPA, CCPA/CPRA, LGPD, POPIA) as applicable.
**Judgement** — when consent is the wrong basis; when a feature should be refused rather than
papered over; how to read a regulator's guidance rather than a blog about it.
**Depth ladder** — L1 maintains the inventory and notice · L2 runs DPIAs and DSAR operations ·
L3 shapes product design and vendor strategy · L4 sets the organisation's privacy posture and
represents it to a regulator.
**Artefacts** — ROPA, DPIA, notice, consent records, DSAR log, deletion evidence, subprocessor list.
**Fails as** — notice drafter who never looks at the data flows; approves everything with a caveat.
**Works with** — engineering, security, counsel, product, data.
**Hire signal** — asks to see the data flow before the policy; can explain a deletion path through
backups; knows the difference between anonymised and pseudonymised without hedging.
**Growth** — privacy manager → DPO → head of privacy or counsel.
**Credentials** — CIPP/E, CIPM are useful vocabulary, not evidence of judgement.

### L2 · Product counsel

**Mission** — Turn what the product does into terms that hold, and stop the things that will not.
**Accountable for** — R3 R5
**Decides** — contract structure, terms wording, IP position, risk allocation.
**Consults** on product behaviour, data practice, marketing claims.
**Core skills** — contract drafting and negotiation (MSA, DPA, SLA, ToS, EULA); IP (ownership,
assignment, licensing, trademark, open-source obligations); consumer law and refund rights;
employment and contractor classification; liability and indemnity; dispute and takedown processes;
advertising claim substantiation; jurisdiction-by-jurisdiction launch review; corporate basics
(entity, equity, cap table).
**Judgement** — when a term is unenforceable theatre; how much risk a small company can actually
carry; when to escalate to specialist counsel rather than improvise.
**Depth ladder** — L1 reviews terms and contracts · L2 structures deals and launch reviews ·
L3 owns the legal architecture of the product · L4 is general counsel for a scaling company.
**Artefacts** — terms, DPA, contract register, IP assignment, launch legal review, takedown process.
**Fails as** — copies a competitor's terms; writes promises the product does not keep.
**Works with** — founder, privacy, compliance, sales.
**Hire signal** — reads your product description and asks the three questions that reveal the real
risk.
**Growth** — counsel → senior counsel → GC or founder.

### L3 · Compliance / regulatory lead

**Mission** — Know which regimes bind this product in each market, and keep the evidence current.
**Accountable for** — R4 R12 O8
**Decides** — applicability, control requirements, evidence standards, audit readiness.
**Consults** on product changes; **escalates** licensing questions to counsel.
**Core skills** — regulatory mapping per market and sector; licence application processes and their
timelines; control frameworks (ISO 27001 Annex A, SOC 2 TSC, PCI DSS, sector schemes) read as
requirements rather than badges; evidence collection and retention; internal audit and gap
assessment; regulator communication; horizon scanning (AI Act, Cyber Resilience Act, Data Act,
accessibility law, store policy); training and attestation.
**Judgement** — distinguishing an obligation from a good practice; knowing when a certification is
a sales requirement rather than a control; refusing to certify ahead of operating the control.
**Depth ladder** — L1 maintains the calendar and evidence · L2 runs gap assessments and remediation ·
L3 owns the compliance programme and its audits · L4 represents the company to regulators.
**Artefacts** — regime register, control register, evidence store, compliance calendar, audit report.
**Fails as** — certificate collector; discovers obligations during an incident.
**Works with** — privacy, security, counsel, engineering, procurement.
**Hire signal** — can produce a control's evidence for last month without preparation.
**Growth** — compliance analyst → manager → head of compliance.

### L4 · Trust and safety lead

**Mission** — Decide what the product will not permit, and stop it before it harms someone.
**Accountable for** — R6 P10 (policy) O3 (abuse incidents)
**Decides** — policy, enforcement ladder, tooling priorities, escalation. **Consults** on product
design and legal; **has authority** to remove content or accounts.
**Core skills** — policy writing that survives edge cases; enforcement ladders and proportionality;
moderation tooling and queue design; appeal handling; harm-specific playbooks (self-harm, threats,
CSAM escalation to authorities, fraud, harassment); spam and sybil defence; detection rules and
metrics; moderator welfare and rotation; law-enforcement request handling; transparency reporting;
regulatory duties for platforms.
**Judgement** — consistency under pressure; when a rule produces unjust outcomes; how to act fast
without becoming arbitrary.
**Depth ladder** — L1 reviews reports against policy · L2 owns a harm area and its metrics ·
L3 builds the policy and tooling system · L4 sets the safety strategy and represents it publicly.
**Artefacts** — policy, enforcement guidelines, appeals log, transparency report, escalation matrix.
**Fails as** — inconsistent enforcement; policy written for the press release rather than the queue.
**Works with** — product, counsel, support, engineering.
**Hire signal** — walks through a genuinely hard case and explains the trade-off without flinching.
**Growth** — moderator → policy → head of trust and safety.

### L5 · Fraud and risk analyst

**Mission** — Find the money and trust leaking out, and close it without punishing honest users.
**Accountable for** — R6 (fraud) O5 (disputes)
**Decides** — rules and thresholds, verification friction, blocking policy.
**Consults** on product flows and payments.
**Core skills** — fraud typologies (account takeover, payment fraud, refund abuse, promo abuse,
referral farming, SMS pumping, synthetic identity); rules and scoring design; velocity and
anomaly detection; device and behavioural signals; chargeback evidence and representment;
false-positive economics; KYC/KYB where applicable; case management; loss reporting.
**Judgement** — balancing friction against loss; knowing that a 2% false-positive rate is a real
person's bad day.
**Depth ladder** — L1 investigates cases · L2 owns rules for a loss category · L3 designs the
control system and its metrics · L4 sets risk appetite with finance.
**Artefacts** — rules register, loss report, chargeback evidence pack, case log.
**Fails as** — blocks first and asks later; measures only loss, never friction.
**Works with** — payments engineering, support, finance, trust and safety.
**Hire signal** — explains a fraud scheme end to end, including how the attacker profits.
**Growth** — analyst → risk lead → head of risk.

### L6 · Clinical safety officer *(conditional: health products)*

**Mission** — Ensure the software cannot plausibly harm a patient, and that the claim is evidenced.
**Accountable for** — R4 (clinical) R8 (clinical records) R9
**Decides** — hazard controls, residual risk acceptance, release sign-off on clinical grounds.
**Consults** on product design and data; **can veto** a release.
**Core skills** — hazard identification and logging; risk control hierarchy; clinical workflow
knowledge; intended-use and contraindication statements; evidence generation and post-market
surveillance; incident reporting to regulators; clinical audit; usability engineering for medical
devices; working with clinicians without deferring to them.
**Judgement** — when automation removes a check that a human needed; when a "small" UI change alters
clinical risk.
**Depth ladder** — L1 reviews clinical content · L2 owns the hazard log · L3 owns the clinical safety
case and regulatory interaction · L4 is the named clinical safety officer of record.
**Artefacts** — hazard log, clinical safety case, intended-use statement, incident reports.
**Fails as** — rubber stamp; treats safety as a document rather than a design constraint.
**Works with** — product, engineering, regulatory affairs, clinicians.
**Hire signal** — asks what happens when the alert fails to fire, not what happens when it does.
**Growth** — clinical lead → CSO → medical director.

### L7 · Quality and regulatory affairs *(conditional: medical, industrial, automotive)*

**Mission** — Make the management system real enough to pass an audit and useful enough to prevent defects.
**Accountable for** — R12 R4 (certification)
**Decides** — process requirements, document control, audit readiness.
**Consults** on engineering process and change control.
**Core skills** — quality management systems (ISO 13485, IATF 16949, AS9100 as applicable);
design controls and design history files; change control and configuration management; CAPA;
supplier qualification; risk management (ISO 14971); software lifecycle requirements (IEC 62304);
traceability matrices; notified-body and auditor interaction; post-market surveillance.
**Judgement** — when a process exists to satisfy an auditor versus to prevent a defect; how to keep
a QMS lightweight enough for a small team.
**Depth ladder** — L1 maintains records · L2 runs audits and CAPA · L3 owns the QMS and
certification · L4 represents the company to regulators and notified bodies.
**Artefacts** — QMS documentation, design history file, traceability matrix, audit findings, CAPA log.
**Fails as** — documentation factory disconnected from engineering reality.
**Works with** — engineering, clinical, manufacturing, counsel.
**Hire signal** — has closed a major non-conformity and can explain the systemic fix.
**Growth** — quality engineer → QA/RA manager → head of regulatory.
