# Roles — delivery, operations and support

Six roles that turn intent into shipped software, and keep it running once strangers use it.

**What world-class looks like in this family:** work becomes real in small increments, the release
process is boring, incidents have a named commander, and support themes visibly change the roadmap.

---

### E1 · Delivery lead / engineering manager

**Mission** — Make the team effective and the delivery predictable, without becoming a status
reporting layer.
**Accountable for** — D1 D2 D3 T11 (team-facing) O6
**Decides** — process, sequencing, staffing, quality gates. **Consults** on architecture and scope;
**does not** silently absorb scope creep.
**Core skills** — planning under uncertainty; dependency and critical-path management; definition of
ready and done; coaching and feedback; hiring and levelling; estimation literacy (and its limits);
risk escalation; stakeholder communication; toil identification; incident follow-through.
**Judgement** — when a deadline should be challenged rather than met; when someone is struggling
versus learning; how to hold quality gates under commercial pressure.
**Depth ladder** — L1 coordinates a small team · L2 owns delivery for a product area ·
L3 builds a team that ships without them · L4 builds an engineering organisation.
**Artefacts** — plan and milestones, ownership table, retro actions, capacity model, debt budget.
**Fails as** — human Jira board; hides bad news until it is unavoidable.
**Works with** — product, engineers, founder, support.
**Hire signal** — tells you a project they should have cancelled; can explain how they knew a date
was wrong.
**Growth** — team lead → manager → director of engineering.

### E2 · Project / programme manager

**Mission** — Keep multi-party work moving, especially where the blockers are outside the team.
**Accountable for** — D3 D4 D12
**Decides** — schedule, dependencies, escalation. **Consults** on scope and budget.
**Core skills** — dependency mapping across teams and vendors; critical-path analysis; risk and
issue logs; procurement and vendor coordination; approval lead-time tracking (store review, OAuth
verification, payments KYB, certification); stakeholder reporting; budget tracking; change control.
**Judgement** — when to escalate early versus absorb; knowing that an unmade decision is the most
common cause of slippage.
**Depth ladder** — L1 tracks tasks and risks · L2 runs a programme with external dependencies ·
L3 rescues complex multi-party delivery · L4 runs a portfolio.
**Artefacts** — plan, RAID log, dependency register, escalation record, launch runbook.
**Fails as** — status reporter; optimises the chart rather than the outcome.
**Works with** — delivery lead, vendors, legal, founder.
**Hire signal** — can describe a dependency they surfaced before it became a delay.
**Growth** — PM → senior PM → programme director.

### E3 · Support lead

**Mission** — Make help fast, honest and affordable — and feed what it teaches back into the product.
**Accountable for** — D11 O2
**Decides** — channels, hours, SLAs, escalation thresholds, refund discretion within policy.
**Consults** on product design and messaging.
**Core skills** — queue design and staffing models; macro and help-centre authoring; ticket taxonomy
and theme analysis; severity and escalation logic; refund and dispute handling within policy;
difficult-conversation handling; multi-language coverage; support tooling and automation (without
deflecting people into a maze); cost per ticket management.
**Judgement** — when to break a policy for a person; when a ticket is a product bug in disguise;
when deflection becomes abandonment.
**Depth ladder** — L1 answers tickets well · L2 owns a channel and its quality · L3 builds the support
system and its metrics · L4 sets service strategy and its economics.
**Artefacts** — help centre, macros, SLA definitions, theme reports, escalation matrix.
**Fails as** — a human shield between users and the truth; measures volume, not resolution.
**Works with** — product, engineering, trust and safety, finance.
**Hire signal** — reads three angry tickets and separates the product bug from the feelings.
**Growth** — support agent → team lead → head of support or customer experience.

### E4 · Incident commander

**Mission** — Run the worst hour calmly, and make sure the next one is less likely.
*Usually a secondary role held on rotation by an SRE, tech lead or founder — but it must be named
before the incident, not during it.*
**Accountable for** — O3 R9
**Decides** — severity, mitigation path, who is pulled in, when to communicate and when to stop.
**Consults** widely; **overrides** individual engineers during the incident.
**Core skills** — severity classification; structured command (roles, handoffs, timeboxing);
communication cadence and templates; mitigation versus root cause discipline; stakeholder and
regulator notification triggers; timeline capture; blameless postmortem facilitation; action
tracking.
**Judgement** — acting with partial information; knowing when to roll back versus roll forward;
resisting the urge to debug personally.
**Depth ladder** — L1 participates usefully · L2 commands a SEV-2 · L3 commands multi-team incidents
and improves the process · L4 builds incident culture across an organisation.
**Artefacts** — incident timeline, comms record, postmortem, owned actions.
**Fails as** — becomes a second debugger; lets an incident drift without updates.
**Works with** — SRE, engineering, support, comms.
**Hire signal** — narrates a real incident with timing and decisions, not just the fix.
**Growth** — on-call engineer → IC → reliability lead.

### E5 · IT and internal operations administrator

**Mission** — Keep the machines, accounts and access that the company runs on from becoming the
weakest link.
**Accountable for** — D1 (access) R1 (internal) O12
**Decides** — device and account standards, access provisioning, offboarding.
**Consults** on security policy and procurement.
**Core skills** — identity and access management; SSO and MFA enforcement; device management and
encryption; onboarding and offboarding checklists; licence and asset inventory; backup of company
data; vendor account ownership; audit-log retention; phishing resistance training.
**Judgement** — friction versus security for staff; refusing shared credentials; treating an intern's
laptop as seriously as a server.
**Depth ladder** — L1 provisions accounts · L2 runs the estate and its controls · L3 designs access
architecture with security · L4 owns internal IT strategy.
**Artefacts** — access register, offboarding checklist, device inventory, licence register.
**Fails as** — ticket taker who grants whatever is asked; ex-employees with live access.
**Works with** — security, finance, delivery lead.
**Hire signal** — can show an offboarding run from last month, complete.
**Growth** — IT admin → IT lead → security operations.

### E6 · Procurement and vendor manager

**Mission** — Buy well, and be able to leave.
**Accountable for** — D4 O11 (with finance)
**Decides** — vendor selection within budget, contract terms, renewal or exit.
**Consults** on security and privacy review; **cannot** sign without counsel.
**Core skills** — requirements and comparison matrices; total cost of ownership; contract terms
(term, termination, price escalation, data processing, SLA credits); security and privacy due
diligence; negotiation; renewal calendar; vendor risk concentration; offboarding and data deletion
confirmation.
**Judgement** — when a cheaper vendor costs more in integration; when lock-in is acceptable because
the exit is trivial.
**Depth ladder** — L1 tracks subscriptions · L2 negotiates renewals and runs due diligence ·
L3 owns the vendor portfolio and its risk · L4 sets procurement strategy.
**Artefacts** — vendor register, contract calendar, due-diligence records, exit plans.
**Fails as** — auto-renewal by inattention; buys features nobody uses.
**Works with** — finance, security, privacy, engineering.
**Hire signal** — has cancelled a contract and migrated off it, and can say what it cost.
**Growth** — ops → procurement lead → chief of staff.
