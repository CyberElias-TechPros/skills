# Archetype catalogue

Eighty-five named presets, grouped into six families. An archetype is a shortcut, not a
verdict: it gives you a starting tier, the areas that deserve depth, and the failure mode that
kills products of that kind most often.

Every row carries **C** (complexity C0–C5), **A** (assurance A0–A4) and **P** (purpose depth
P1–P7) as defined in [`PROFILING.md`](PROFILING.md). Where a product is a hybrid, profile the
riskiest slice and take the maximum, not the average.

Read the last column first. If the *classic failure* describes your plan, you have found something
worth an hour of your time.

---

## Family 1 — Consumer, social and media

| Archetype | What it is | C | A | P | Deep areas | Classic failure |
| --- | --- | --- | --- | --- | --- | --- |
| **Social feed network** | Public posting, follows, algorithmic distribution | C4 | A2 | P4 | P2 P12 R6 T8 D9 | Engagement metrics quietly reward harm |
| **Messaging and chat** | 1:1 and group threads, presence, media, read state | C4 | A2 | P5 | T8 R1 R6 T4 O1 | Delivery and ordering guarantees on flaky networks |
| **Short-video and creator platform** | Upload, transcode, recommend, pay creators | C5 | A2 | P4 | T7 T12 R6 P10 R5 | Moderation cost grows faster than revenue |
| **Dating** | Matching, messaging, verification, safety tooling | C3 | A2 | P4 | R6 R7 R10 P12 R1 | One safety incident ends trust permanently |
| **Music and podcast streaming** | Catalogue, licensing, playback, royalties | C4 | A2 | P4 | T12 R5 T7 O5 | Royalty and licence accounting, not playback |
| **Video streaming (OTT)** | Catalogue, DRM, CDN, recommendations | C5 | A2 | P4 | T7 T12 R5 D7 | Bandwidth economics and content licensing |
| **Casual or mobile game** | Levels, in-app purchases, ads, live ops | C3 | A1 | P2 | T7 D7 O5 R10 | Store commission and ad-fill assumptions |
| **Live-service game** | Persistent worlds, seasons, social systems, anti-cheat | C5 | A2 | P4 | T8 O7 R6 T12 | Economy exploits and the content treadmill |
| **Wellness and fitness tracker** | Logging, streaks, coaching, wearable sync | C2 | A2 | P2 | P12 R2 D10 P9 | Silent abandonment, not downtime |
| **Mental health and meditation** | Guided content, journalling, crisis routing | C2 | A3 | P2 | R7 R10 R2 P9 | A crisis arriving through a UI with no escalation path |
| **News and publishing** | Editorial CMS, distribution, subscription | C2 | A2 | P3 | P10 P12 D9 R7 | Editorial control versus algorithmic reach |
| **Community, forum and Q&A** | Threads, reputation, moderation | C3 | A2 | P4 | P10 R6 O2 T8 | Moderation debt and moderator burnout |
| **Local discovery and reviews** | Listings, reviews, ranking, maps | C3 | A2 | P4 | P10 R6 P12 D9 | Review fraud and opaque ranking |
| **Personal utility** | Notes, scanner, weather, calculator, converter | C1 | A0 | P2 | D7 P3 O6 | Discovery and retention; engineering was never the risk |

## Family 2 — Commerce, money and markets

| Archetype | What it is | C | A | P | Deep areas | Classic failure |
| --- | --- | --- | --- | --- | --- | --- |
| **D2C e-commerce** | Catalogue, cart, checkout, fulfilment, returns | C3 | A3 | P5 | O5 R4 T7 R6 | Conversion optimised while refunds and fraud are ignored |
| **Two-sided marketplace** | Supply, demand, matching, take rate, trust | C4 | A3 | P5 | R6 R4 O5 P1 T4 | Liquidity never reached; disintermediation begins |
| **On-demand delivery and logistics** | Dispatch, routing, live tracking, proof of delivery | C5 | A3 | P5 | T8 R6 O10 T7 | Dispatch economics and failed-delivery liability |
| **Travel booking** | Search, availability, payment, cancellation | C3 | A2 | P4 | T4 O5 R3 P11 | Supplier inventory drift and refund policy conflicts |
| **Events and ticketing** | Inventory, seating, payments, entry control | C3 | A3 | P5 | R6 T7 O5 R1 | Scalping, queue fairness, launch-day spikes |
| **Payments and PSP** | Authorisation, capture, settlement, disputes | C4 | A4 | P7 | R1 R4 T8 R8 T7 | Reconciliation and chargeback evidence |
| **Wallet and P2P transfer** | Balances, transfers, top-ups, KYC | C4 | A4 | P5 | R1 R4 R6 T8 | Fraud loss and unrecoverable mistaken transfers |
| **Lending, credit and BNPL** | Underwriting, disbursement, repayment, collections | C4 | A4 | P5 | R4 R7 R8 T13 R6 | Adverse selection and fairness of the decision model |
| **Investing and brokerage** | Orders, positions, market data, statements | C5 | A4 | P5 | T7 T8 R4 R8 R9 | Order correctness under load and regulatory reporting |
| **Neobank and core banking** | Accounts, ledgers, transfers, statements | C5 | A4 | P7 | R1 R4 R8 R9 T8 | Ledger integrity and regulatory capital evidence |
| **Insurance and claims** | Quotes, policies, claims, payouts | C4 | A4 | P5 | R4 R7 R8 P10 | Claims decisions that cannot be explained |
| **Crypto wallet and exchange** | Keys, custody, trading, on-ramp | C4 | A4 | P5 | R1 R4 R6 R9 | Irreversible loss and custody liability |
| **DeFi protocol and smart contracts** | On-chain logic, liquidity, governance | C5 | A4 | P6 | R1 R4 T2 R8 | Immutable bugs with immediate financial effect |

## Family 3 — Work, productivity and enterprise

| Archetype | What it is | C | A | P | Deep areas | Classic failure |
| --- | --- | --- | --- | --- | --- | --- |
| **Project and task management** | Tasks, boards, dependencies, notifications | C3 | A2 | P4 | T5 P1 T7 O7 | Feature parity race with entrenched incumbents |
| **Docs and knowledge base** | Pages, structure, search, permissions | C4 | A2 | P4 | T8 P1 T7 T10 | Permissions leaking across shared hierarchies |
| **Real-time collaboration** | Whiteboard, video, multiplayer editing | C5 | A2 | P4 | T8 T7 T12 R1 | Conflict resolution and call quality under poor networks |
| **Email, calendar and scheduling** | Inbox, events, invites, time zones | C4 | A3 | P4 | T8 T4 R2 P11 | Time zones, DST and invite loops |
| **CRM and sales engagement** | Contacts, pipeline, sequences, reporting | C3 | A3 | P4 | T5 R8 P12 D9 | Data quality collapse and privacy of contact data |
| **HR, payroll and recruiting** | People records, pay runs, hiring | C3 | A4 | P5 | R2 R4 R8 T5 | Payroll correctness and statutory filings |
| **Helpdesk and ITSM** | Tickets, SLAs, queues, knowledge | C3 | A2 | P5 | T8 O2 R8 P10 | SLA reporting that nobody trusts |
| **Design and creative tools** | Canvas, assets, versioning, export | C4 | A2 | P2 | T7 T8 R5 P9 | Performance on large files and format lock-in |
| **Analytics and BI** | Dashboards, models, sharing, alerts | C4 | A3 | P6 | R8 T7 R2 P12 | Metrics that disagree with each other |
| **Data platform, ETL and warehouse** | Ingestion, modelling, lineage, access | C5 | A3 | P7 | T3 T7 R8 R2 | Silent data corruption and unbounded cost |
| **Internal admin and back-office** | Operational tooling for staff | C2 | A2 | P3 | T5 R8 P1 O1 | Every employee is an administrator |
| **Field service and scheduling** | Jobs, dispatch, offline capture, proof | C3 | A3 | P5 | T8 P11 O10 R6 | Sync conflicts in the field and lost job records |
| **Document management and e-signature** | Storage, versioning, signatures, retention | C3 | A3 | P4 | R3 R8 T3 R5 | Signature validity and retention disputes |
| **ERP and supply chain** | Inventory, orders, suppliers, costing | C5 | A3 | P5 | T3 T4 R8 O10 | Migration failure on decades of customisation |
| **LMS and e-learning** | Courses, progress, cohorts, credentials | C3 | A2 | P4 | P9 R10 P10 O5 | Completion collapse after enrolment |
| **Assessment and proctoring** | Tests, scoring, identity, invigilation | C3 | A4 | P5 | R2 R10 R8 R7 | False accusations and unverifiable identity checks |

## Family 4 — Industry verticals

| Archetype | What it is | C | A | P | Deep areas | Classic failure |
| --- | --- | --- | --- | --- | --- | --- |
| **Clinical records (EHR)** | Patient records, orders, results, notes | C5 | A4 | P5 | R4 R2 R8 T8 R9 | Interoperability and clinical safety cases |
| **Telehealth and prescribing** | Consultations, prescribing, pharmacy routing | C4 | A4 | P5 | R4 R10 R8 R3 | Jurisdiction-by-jurisdiction prescribing rules |
| **Medical device software (SaMD)** | Regulated diagnostic or therapeutic software | C4 | A4 | P5 | R4 R8 R9 T8 | Certification deferred until after the design froze |
| **Diagnostics and imaging AI** | Detection, triage, reporting support | C5 | A4 | P6 | T13 R4 R8 R7 | Sensitivity claims that do not survive real data |
| **Real estate and property management** | Listings, tenancies, maintenance, payments | C3 | A2 | P4 | O5 T5 R6 P11 | Trust and payment disputes between parties |
| **Legal case management and e-discovery** | Matters, documents, review, privilege | C4 | A3 | P4 | R2 R8 R3 T5 | Privilege leaks and discovery volume |
| **Government and civic services** | Applications, eligibility, case work | C4 | A4 | P5 | R4 P9 R2 R1 | Accessibility and eligibility explainability |
| **Identity and verification (eID)** | Proofing, authentication, credentials | C5 | A4 | P7 | R2 R4 R1 T5 | False accepts, false rejects and recovery abuse |
| **Agritech and farm management** | Plots, inputs, yields, advisory, traceability | C3 | A2 | P4 | T8 P11 O10 R6 | Connectivity assumptions and seasonality |
| **Manufacturing MES and industrial** | Production, quality, machine integration | C5 | A4 | P5 | T8 R9 O6 T9 | Downtime cost and unsafe manual overrides |
| **Energy, grid and utilities** | Metering, billing, control, outage response | C5 | A4 | P5 | R9 T8 R4 R1 | Availability expectations that exceed the budget |
| **Construction and BIM** | Models, documents, site workflows, RFIs | C4 | A3 | P5 | T3 T7 R5 O10 | Model size and version chaos across parties |
| **Hospitality and restaurant POS** | Orders, tables, kitchen, payments | C3 | A3 | P5 | T8 O5 R4 T10 | Offline failure at the busiest hour |
| **Nonprofit and membership** | Donors, members, events, receipts | C3 | A3 | P5 | O5 R4 R3 P9 | Donor data stewardship and receipt compliance |

## Family 5 — Infrastructure, platforms and developer tools

| Archetype | What it is | C | A | P | Deep areas | Classic failure |
| --- | --- | --- | --- | --- | --- | --- |
| **Multitenant SaaS platform** | Shared product, isolated tenants, roles | C4 | A3 | P7 | T5 T2 T3 R1 | One tenant seeing another's data |
| **API and developer platform** | Contracts, keys, quotas, docs, SDKs | C5 | A3 | P7 | T4 T10 O7 D11 | Breaking changes and unusable documentation |
| **Notification infrastructure** | Email, SMS, push, routing, deliverability | C4 | A3 | P7 | T7 T8 R6 O1 | Deliverability collapse and SMS fraud |
| **Search and indexing** | Crawl or ingest, rank, query, relevance | C5 | A3 | P7 | T7 R8 T12 | Relevance regressions nobody measures |
| **Database and storage service** | Persistence, replication, backup, recovery | C5 | A4 | P7 | T3 T8 R9 T9 | Durability claims untested by restore |
| **Observability platform** | Logs, metrics, traces, alerting | C4 | A3 | P7 | T7 R2 T12 O1 | Ingest cost exceeding customer value |
| **Security product** | Detection, response, policy enforcement | C5 | A4 | P7 | R1 R9 T8 R5 | False positives eroding operator trust |
| **AI model and agent platform** | Inference, tooling, evals, guardrails | C5 | A4 | P7 | T13 R4 T12 R1 | Silent quality drift and unbounded agent authority |
| **CDN and media infrastructure** | Edge delivery, caching, transcoding | C5 | A3 | P7 | T7 T12 R1 R9 | Cache poisoning and egress economics |
| **IoT platform and device management** | Fleet provisioning, telemetry, OTA | C5 | A4 | P7 | T8 R1 R9 O6 | Fleet-wide bricking from a bad update |
| **App store and marketplace infrastructure** | Listings, review, payouts, policy | C5 | A4 | P7 | R6 R4 T7 R1 | Policy enforcement inconsistency and payout errors |
| **Blockchain node or protocol** | Consensus, state, clients, upgrades | C5 | A4 | P7 | R1 R4 T2 R8 | Consensus bugs and unrecoverable forks |
| **Subscription billing platform** | Plans, invoices, dunning, tax, proration | C4 | A4 | P7 | T4 R4 O5 T8 | Proration and tax edge cases |
| **Low-code and no-code platform** | User-defined apps, permissions, publication | C5 | A3 | P7 | T5 T2 T10 R1 | Customers building things you cannot support |
| **Game engine and graphics** | Rendering, physics, tooling, export | C5 | A2 | P6 | T7 T12 R5 O6 | Performance regressions across device generations |
| **Operating system, runtime or browser** | Platform primitives and compatibility | C5 | A4 | P7 | R1 T9 O6 R9 | Backwards compatibility obligations lasting decades |

## Family 6 — Physical, embedded and spatial

| Archetype | What it is | C | A | P | Deep areas | Classic failure |
| --- | --- | --- | --- | --- | --- | --- |
| **Firmware (non-safety)** | Device logic, connectivity, updates | C4 | A3 | P2 | T8 T9 O6 R9 | Unrecoverable update and no rollback path |
| **Safety-critical embedded** | Medical, automotive, industrial control | C5 | A4 | P2 | R4 R8 R9 T9 | Certification started after architecture froze |
| **Consumer IoT device and app** | Hardware plus companion app plus cloud | C4 | A2 | P3 | T8 R1 O6 R2 | Setup failure and abandoned devices |
| **Robotics and autonomy** | Perception, planning, actuation, safety | C5 | A4 | P5 | R9 T8 T13 R1 | Long-tail edge cases with physical consequences |
| **Automotive and in-vehicle** | Infotainment, telematics, driver assistance | C5 | A4 | P4 | R9 T8 O6 R4 | Update safety and field failure liability |
| **AR, VR and spatial** | Immersive interaction, 3D content | C4 | A2 | P3 | T7 P9 R2 D7 | Comfort, ergonomics and device fragmentation |
| **Voice assistant and skills** | Conversational voice interfaces | C3 | A2 | P3 | R2 T13 P7 P12 | Misrecognition in real accents and noise |
| **Wearable companion** | Watch or band app plus health data | C3 | A3 | P3 | T8 R2 O6 P9 | Battery, background limits and data trust |
| **Kiosk and digital signage** | Fixed-location public interface | C2 | A2 | P2 | T8 O1 R1 O6 | Physical access and unattended failure |
| **Browser extension** | In-page augmentation with host permissions | C2 | A3 | P3 | D7 R1 R2 O6 | Permission overreach and store removal |
| **CLI and developer utility** | Terminal-first tooling | C2 | A1 | P2 | T4 O6 R5 D7 | Compatibility breakage across environments |
| **Static site and marketing page** | Content, forms, analytics, SEO | C0 | A1 | P1 | D7 P9 R2 D8 | Privacy notice that does not match the tags on the page |

---

## Deep dives — the eight archetypes with obligations you cannot improvise

### Payments and money movement

Beyond the standard areas, this archetype adds: **double-entry ledger** with reconciliation to the
provider, **idempotency keys** on every state-changing call, **dispute and chargeback evidence**
retention, **settlement timing** reflected in cash flow, **KYC/AML** where funds are held or paid
out, **sanctions screening** where cross-border, **PCI scope reduction** via hosted fields, and a
**reconciliation report a finance person can sign**.

Evidence demanded: a rehearsal of a failed-then-retried payment, a refund, a chargeback with
evidence, and a month-end reconciliation. Gate: G4 cannot pass without all four.

### Healthcare and medical device software

Adds: **clinical safety case** and hazard log, **intended-use statement** that bounds the product,
**traceability** from requirement to risk control to test, **change control** that treats any
behavioural change as a regulated change, **audit trail** that is tamper-evident, **role-based
clinical access**, **interoperability standards** (HL7/FHIR where relevant), **data retention** set
by statute rather than preference, and **incident reporting** to a regulator within a defined window.

Evidence demanded: hazard log with residual risk accepted by a named clinical owner; design history
that an auditor could follow. Gate: G3 and G4 require a signatory who is not the builder.

### Marketplaces

Adds: **liquidity metric** per geography and category, **supply vetting and periodic re-vetting**,
**dispute and refund adjudication** with published rules, **payout and KYC** for sellers,
**marketplace-facilitator tax**, **review integrity**, **disintermediation controls**, and a
**cold-start seeding plan** for each new market.

Evidence demanded: the rules a seller and buyer agree to, and a worked example of a dispute from
complaint to payout. Gate: G5 requires the dispute path to be staffed.

### AI and agentic products

Adds: **bounded authority** — every action has a scope, a confirmation boundary, an undo, and an
audit entry; **evaluation set** with pass thresholds in CI; **prompt injection and data exfiltration
defences**; **model and prompt versioning**; **fallback provider**; **cost ceilings per user and per
request**; **disclosure** the user can understand; **human-in-the-loop** for consequential actions;
**deprecation plan** for the model you depend on.

Evidence demanded: eval scores before and after the last model change, and one red-team finding
closed. Gate: G4 requires the eval harness, not just a demo.

### Real-time collaboration

Adds: **conflict resolution model** chosen explicitly (CRDT, OT, last-write-wins with visible loss),
**presence and cursor semantics**, **offline queue and replay**, **document versioning and restore**,
**latency budget per interaction**, **degraded mode** when the sync service is down, and
**multi-region consistency** decisions.

Evidence demanded: a two-device, one-offline test that reconciles without loss. Gate: G4.

### Safety-critical embedded and industrial

Adds: **hazard analysis**, **fail-safe and fail-operational states**, **watchdogs**, **update
integrity and rollback**, **field failure reporting**, **long-term support commitments** measured in
years, **certification evidence** (or its sector equivalent), and **decommissioning** that cannot
strand devices in the field.

Evidence demanded: a fault-injection test with the outcome recorded; a support commitment with a
named owner. Gate: G4 and G5 require independent review.

### Platforms and developer ecosystems

Adds: **published contracts** with versioning, **deprecation windows** measured in months,
**developer support as a product surface**, **sandbox and test credentials**, **quota and abuse
policy**, **status page and incident comms for developers**, and **ecosystem economics** — whether
the platform's success is aligned with its builders'.

Evidence demanded: a breaking change executed once with notice and migration. Gate: G5.

### Consumer social at scale

Adds: **content policy** with enforcement ladder, **reporting and appeals**, **moderator tooling and
welfare**, **harm-specific flows** (self-harm, threats, minors), **recommendation transparency**,
**age assurance** where applicable, **spam and sybil defence**, and **regulatory duties** that now
attach to platforms in the EU and UK.

Evidence demanded: a sampled review of enforcement decisions, and an appeal that was actually
upheld. Gate: G3 and G5.

---

## Atlas — further forms, mapped

Products you will meet that are not distinct archetypes, with the nearest preset to profile against.
Use the preset's tier as a starting point, then score the axes.

| Form | Nearest archetype | Note |
| --- | --- | --- |
| Sports betting, fantasy sports | Events and ticketing | A4 on the money path; licensing per jurisdiction |
| Ride-hailing, car sharing, parking | On-demand delivery | Dispatch plus identity plus payments |
| Food delivery, grocery | On-demand delivery | Inventory freshness is the hard part |
| Salon, clinic and studio booking | Field service and scheduling | No-show economics dominate |
| Insurance comparison, brokerages | Insurance and claims | Lead quality and regulated advice boundaries |
| Expense management, tax filing | ERP and supply chain | Statutory formats and audit trails |
| Payroll and benefits | HR, payroll and recruiting | Filing correctness over features |
| Clinical trial management | Clinical records | Protocol versioning and audit |
| Dental, veterinary, optical practice systems | Clinical records | Lower regulation, same record obligations |
| School administration, timetabling | LMS and e-learning | Guardians as secondary users |
| Church, club and membership systems | Nonprofit and membership | Donations and volunteering |
| Fleet telematics, vehicle tracking | IoT platform | Consent and employment law collide |
| Vending, metering, utilities telemetry | IoT platform | Connectivity cost per device |
| Voting and election systems | Safety-critical embedded | Assurance is the entire product |
| Airline, hotel and rail reservation | Travel booking | Inventory and overbooking policy |
| Hotel property management | Hospitality and POS | Offline operation at check-in |
| Warehouse and inventory management | ERP and supply chain | Barcode reality versus clean data |
| Manufacturing quality and traceability | Manufacturing MES | Recall-grade records |
| Digital twin and simulation | Data platform | Model validity, not UI |
| CAD and 3D modelling | Design and creative tools | File format longevity |
| Scientific computing and HPC | Data platform | Reproducibility |
| Password managers and secrets | Database and storage | Zero-knowledge claims must be true |
| VPN and privacy tools | Operating system or runtime | Threat model is the product |
| Backup and sync | Database and storage | Restore is the product |
| Screen recording, OCR, transcription | Design and creative tools | Local processing expectations |
| Translation and language learning | LMS and e-learning | Accuracy claims and cultural context |
| Budgeting and personal finance | Wallet and P2P | Read-only aggregation is still A2 |
| Period, fertility and medication trackers | Wellness tracker | Special-category data, A3 |
| Habit, mood and journalling | Wellness tracker | Crisis escalation if harm is plausible |
| Recipe, meal planning, diet | Wellness tracker | Health claims trigger A3 |
| Citation and reference managers | Docs and knowledge base | Metadata fidelity |
| Flashcards and spaced repetition | LMS and e-learning | Retention measurement |
| Public transit and journey planning | Travel booking | Real-time data licensing |
| Community events and meetups | Community and forum | Trust and safety at small scale |
| Freelance and job boards | Two-sided marketplace | Disintermediation from day one |
| Dating-adjacent social (friendship, networks) | Dating | Safety tooling is not optional |
| Personal CRM and contact managers | CRM and sales | Privacy of third-party data |
| Browser-based IDEs and sandboxes | Developer platform | Isolation and resource limits |
| Package registries | API and developer platform | Supply-chain integrity |
| Secrets and key management | Security product | Irreversible loss scenarios |
| Status pages and incident comms | Notification infrastructure | Reliability of the reliability tool |
| Feature flags and experimentation | API and developer platform | Assignment correctness |
| Customer data platforms | Data platform | Consent propagation |
| Chatbots and support assistants | AI and agentic | Bounded authority and escalation to humans |
| Meeting transcription and notes | Real-time collaboration | Consent from every participant |
| Digital signage networks | Kiosk and signage | Unattended failure and content control |
| Smart home hubs and apps | Consumer IoT | Setup failure and family permissions |
| Drones and UAV control | Robotics and autonomy | Regulatory certification by class |
| Point-of-sale terminals | Hospitality and POS | Payment certification and offline modes |
| Loyalty and rewards | D2C e-commerce | Fraud and liability accounting |
| Affiliate and referral networks | Two-sided marketplace | Attribution and fraud |
| Subscription boxes | D2C e-commerce | Churn and fulfilment timing |
| Print-on-demand and custom goods | D2C e-commerce | File validation and reprint costs |
| Real-time translation earpieces | Wearable companion | Latency and misrecognition |

---

## How to use this catalogue without being used by it

1. **Score the axes first, then match.** If you match an archetype first, you will unconsciously
   shape the product to fit the preset.
2. **Read the classic failure.** It is the cheapest warning in this repository.
3. **Take the maximum, not the average**, when a product spans archetypes.
4. **Never infer tier from category.** A "simple" booking app that takes deposits is A3. A
   "complex" game engine is A2.
5. **Re-profile when axes 5–10 move** — harm, data, money, content, decision authority, autonomy.
   Those six are what change assurance, and assurance is the expensive axis.
