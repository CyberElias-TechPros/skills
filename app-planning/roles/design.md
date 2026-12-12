# Roles — design

Six design roles. Design in app planning is not decoration: it is the discipline that decides what
the product asks of a person, and what happens when they are tired, interrupted or on a bad
connection.

**What world-class looks like in this family:** every state is designed, accessibility is a
constraint rather than a phase, the design system is smaller than the product, and a stranger can
complete the core task without instruction.

---

### B1 · UX / interaction designer

**Mission** — Design the sequence of decisions a person makes, not the arrangement of boxes.
**Accountable for** — P6 P7
**Decides** — flows, navigation model, interaction patterns, error and recovery behaviour.
**Consults** on visual design, accessibility, technical feasibility.
**Core skills** — task and flow modelling; information architecture; interaction patterns and their
platform conventions; state design (empty, loading, partial, error, offline, permission-denied);
error prevention and recovery; microcopy judgement; wireframing and prototyping; usability test
moderation; accessibility-aware interaction design (focus order, announcements, target size);
designing for interruption and resumption.
**Judgement** — how much to explain versus let people discover; when a wizard is kinder than a
form; when the correct design is fewer features.
**Depth ladder** — L1 produces clear wireframes · L2 owns a flow end to end and its states ·
L3 designs systems of interaction that scale across surfaces · L4 changes how people think about
the problem.
**Artefacts** — flows, wireframes, prototypes, state inventory, interaction spec, usability findings.
**Fails as** — draws screens without deciding the sequence; designs only the happy path.
**Works with** — product, research, UI, frontend.
**Hire signal** — walks you through a flow where the hard part was a failure case; can name a design
they removed.
**Growth** — designer → senior → design lead or principal designer.

### B2 · UI / visual designer

**Mission** — Make the product legible, trustworthy and pleasant under real conditions: small
screens, bright light, tired eyes.
**Accountable for** — P8
**Decides** — type, colour, spacing, hierarchy, iconography, imagery; **consults** on brand.
**Core skills** — typography (scale, rhythm, legibility at small sizes); colour systems with
measured contrast; spacing and layout grids; iconography; visual hierarchy; platform adaptation;
dark mode and high-contrast handling; asset production and export; design-to-code literacy;
brand expression within constraints.
**Judgement** — resisting decorative choices that cost contrast or performance; knowing when
platform convention beats brand expression.
**Depth ladder** — L1 produces polished screens · L2 owns the visual system for a surface · L3 sets
the product's visual language · L4 defines a brand that survives product growth.
**Artefacts** — UI specs, tokens, asset library, contrast audit.
**Fails as** — portfolio pieces that fail accessibility; inconsistent one-off screens.
**Works with** — UX, design system, frontend, brand.
**Hire signal** — shows a screen at 320px width and in sunlight-level contrast without being asked.
**Growth** — UI designer → senior → design system or brand lead.

### B3 · Design system lead

**Mission** — Make consistency cheap and inconsistency visible.
**Accountable for** — P8 T11 (shared components)
**Decides** — token structure, component API, contribution and deprecation process.
**Consults** on accessibility, frontend architecture.
**Core skills** — design tokens and theming; component API design; state coverage per component;
documentation of usage; versioning and deprecation; adoption measurement; accessibility baked into
components; design-to-code parity; contribution governance.
**Judgement** — when to build a component and when to allow a one-off; knowing that a design system
larger than the product is a liability.
**Depth ladder** — L1 maintains components · L2 owns the system and its adoption · L3 runs
multi-product systems with versioning · L4 sets the design infrastructure of an organisation.
**Artefacts** — token file, component library, usage docs, deprecation log.
**Fails as** — builds a cathedral nobody adopts; components without states.
**Works with** — frontend, UI, accessibility, product.
**Hire signal** — can explain how a breaking change to a component was rolled out.
**Growth** — systems designer → design infrastructure lead → principal.

### B4 · Accessibility specialist

**Mission** — Make the product usable by disabled people, and prove it — not claim it.
**Accountable for** — P9 R4 (accessibility obligations)
**Decides** — conformance target, audit method, remediation priority. **Consults** on design and
frontend; **escalates** legal exposure.
**Core skills** — WCAG 2.2 at criterion level; screen reader behaviour on real platforms (NVDA,
VoiceOver, TalkBack); keyboard and switch access; focus management; semantics and ARIA misuse;
contrast and colour independence; text scaling and reflow; motion and vestibular safety; captioning
and transcripts; accessible forms and error handling; cognitive accessibility and plain language;
audit methodology (manual plus automated, with assistive-technology users); accessibility statements
and conformance reports.
**Judgement** — knowing that automated scans catch under a third of issues; when a pattern is
unfixable and the design must change; the difference between conformance and usability.
**Depth ladder** — L1 fixes reported issues · L2 runs audits and remediation plans ·
L3 builds accessibility into the process and components · L4 sets the standard and defends it
externally.
**Artefacts** — audit report, remediation backlog, accessibility statement, component guidance.
**Fails as** — overlay vendor; checklist without assistive-technology testing.
**Works with** — design, frontend, QA, legal.
**Hire signal** — navigates your product with a screen reader and finds three real problems in ten
minutes.
**Growth** — specialist → lead → principal accessibility or inclusive design.

### B5 · Content designer

**Mission** — Make the words do the work, especially when something has gone wrong.
**Accountable for** — P7 (copy) P10 (editorial voice)
**Decides** — voice, terminology, error and empty-state copy. **Consults** on legal and safety copy.
**Core skills** — plain-language writing; reading-level control; error message design (what happened,
why, what to do); terminology and glossary discipline; microcopy for permissions and destructive
actions; tone under stress; structured content modelling; localisation-friendly writing; content
testing.
**Judgement** — telling someone bad news honestly; when fewer words are kinder; when copy is
compensating for a design failure.
**Depth ladder** — L1 writes clear UI copy · L2 owns voice and terminology · L3 builds content
systems across a product · L4 sets the editorial standard for an organisation.
**Artefacts** — voice and tone guide, glossary, error catalogue, empty-state library.
**Fails as** — writes marketing into error dialogs; blames the user.
**Works with** — UX, product, support, legal.
**Hire signal** — rewrites your worst error message and makes it both honest and kind.
**Growth** — content designer → lead → head of content design.

### B6 · Prototyper / design engineer

**Mission** — Answer design questions with something real, before the build commits to them.
**Accountable for** — P7 (validation) P8 (feasibility)
**Decides** — fidelity and fidelity cost; when a prototype is enough.
**Consults** on technical feasibility and performance limits.
**Core skills** — rapid front-end implementation; prototyping tools and their limits; realistic data
and edge cases; instrumentation of prototypes; wizard-of-oz and concierge setups; usability test
facilitation; performance-aware prototyping on real devices.
**Judgement** — the cheapest artefact that answers the question; resisting the prototype becoming
the product without an architecture.
**Depth ladder** — L1 builds clickable flows · L2 builds working prototypes with real data ·
L3 runs a prototyping practice that de-risks builds · L4 defines how the organisation validates
before it commits.
**Artefacts** — prototypes, test findings, feasibility notes, throwaway code.
**Fails as** — polished demo that never becomes a specification; prototype promoted to production
by accident.
**Works with** — design, frontend, product, research.
**Hire signal** — builds a working slice of your product in an afternoon, and tells you what it
cannot prove.
**Growth** — prototyper → design engineer → staff engineer.
