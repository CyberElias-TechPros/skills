# From a static directory to an AI Skills Intelligence Platform

*Design note · 2026-12-10 · what it would actually take*

The brief asked for a recommendation to build a platform. This is that recommendation turned into a design with an order of work, a data model, and the failure modes that kill this class of product. It is written to be argued with.

## The premise, stated so it can be falsified

The scarce resource is not skills. It is **trustworthy selection under drift** — knowing which of 260 candidates is current, licensed, safe and actually good for *your* context, this quarter. A static list decays in weeks. A platform is worth building only if it keeps answering that question after the list would have rotted. If nobody re-runs the check, the platform is a CMS with extra steps.

## Ten components, in build order

### 1. Ingestion — make the corpus a fact stream, not a document

*What:* GitHub GraphQL (batch, cheap) plus webhooks for tracked repos; normalise to one record per repository; store raw payload so a score can always be re-derived. *MVP:* nightly batch over ~300 repos — that is a few GraphQL calls and under a minute of runtime. *Fails as:* an unversioned scrape nobody trusts. *Rule:* every derived number carries the payload hash it came from.

### 2. Verification and freshness — the thing the static file cannot do

*What:* re-check existence, rename/transfer, archive status, licence, last push; compute a **drift diff** against the last known state and surface it as an event (`repo.renamed`, `licence.changed`, `repo.archived`). *MVP:* a cron job and a diff table. *Fails as:* re-checking everything daily at full depth and drowning in noise — tier the schedule (high-traffic repos weekly, the long tail monthly).

### 3. Classification — human-in-the-loop, never fully automatic

*What:* the six-type taxonomy plus capability tags, produced by a model, **confirmed by a person**, with the confidence stored. Low confidence routes to a review queue rather than shipping. *MVP:* LLM pre-label, single-click confirm, audit trail. *Fails as:* a classifier that confidently mislabels; the taxonomy is small enough that a wrong label is a curation bug, not a rounding error.

### 4. Scoring — transparent and reproducible, or don't ship it

*What:* replace this repo's star-and-recency heuristic with a documented formula over adoption, maintenance, licence clarity, documentation depth, test presence and issue responsiveness. Publish the weights. Let users re-weight. *Fails as:* an opaque "AI score" that nobody can audit; the first time it ranks a dead repo above a live one, the product loses its credibility permanently.

### 5. Licence and provenance gate — the part that prevents a lawsuit

*What:* SPDX in, obligations out. A policy engine that answers "may we copy this into our product?" per licence class and per use (read / link / vendor / modify / serve over a network for AGPL). Auto-generate the attribution bundle this repo hand-built in `THIRD-PARTY-NOTICES.md`. *Fails as:* a green tick that means "we saw a licence" rather than "this use is permitted".

### 6. Capability and role routing — the actual product surface

*What:* a graph — capability → pack, role → primary pack, organisation → capability coverage → gap. Ask "we are shipping a health app into Nigeria and the EU; what do we need?" and get packs, rows, licences and gaps, not a search results page. *MVP:* the CSVs in this directory, served by a query layer. *Fails as:* another search box. Search is already solved; routing is not.

### 7. Evaluation harness — turn "claims should be checked" into a pass/fail record

*What:* sandboxed execution of agent skills and libraries: install, run declared tests, capture what files and network endpoints were touched, record the result. Publish `evaluation_tests` as evidence rather than "none published". *MVP:* container per skill, syscall and egress logging, a results table. *This is the single highest-value component and the most expensive* — it is also the only one that makes the catalogue a safety product rather than a reading list.

### 8. Agent-native delivery — be queryable by the thing that needs it

*What:* an MCP server and a CLI, so a coding agent can ask "what is the maintained, MIT-licensed pack for accessibility testing?" mid-task and get three rows with dates. *MVP:* read-only MCP over the registry. *Fails as:* an agent tool that returns fifty links; the value is the constraint, not the recall.

### 9. Governance and operations — the boring half

*What:* an SLO for freshness ("no published row older than 30 days"), a review queue with owners, a deprecation path with notice, and an incident path for when a listed repository turns out to be malicious or compromised. *Fails as:* no owner. Every catalogue that dies, dies of unowned curation.

### 10. Measurement — prove it changed an outcome

*What:* instrument adoption (pack opened → repo cloned → used) and outcome (time-to-first-working-control, first-pass audit rate, onboarding time for a role). Without this, the platform cannot justify its cost beyond "the list looks nice". *Fails as:* vanity metrics — stars on the directory, page views, "skills indexed".

## Data model

```
repository(id, url, owner, name, description, licence_spdx, licence_class, stars, pushed_at,
           archived, default_branch, payload_hash, first_seen, last_verified)
observation(id, repository_id, observed_at, stars, licence_spdx, pushed_at, archived,
           raw_payload_hash)                      -- append-only, this is what makes trends real
classification(repository_id, resource_type, capability_tags[], confidence,
               confirmed_by, confirmed_at)
score(repository_id, computed_at, formula_version, adoption, maintenance, licence_clarity,
      docs_depth, test_presence, total)
pack(code, name, domain, owner_role, version)
pack_slot(pack_code, slot, repository_id, rationale, added_at, removed_at)
role(id, name, family, primary_pack, adjacent_pack)
assignment(role_id, pack_code, slot, repository_id)  -- the 1,060 rows in this repo
evaluation(repository_id, run_at, sandbox_image, tests_passed, tests_failed,
           files_touched[], egress[], verdict)
licence_decision(repository_id, use_case, permitted, obligations[], decided_by, decided_at)
```

Two fields carry most of the weight: `observation` is append-only so "is this decaying?" is answerable, and `licence_decision` records a *use*, not a licence — the same repo is fine to link and not fine to vendor.

## Phasing

| Phase | Scope | Effort | What it proves |
|---|---|---|---|
| 0 — Static (this repo) | 280 verified slots, packs, roles, registry schema | done | The curation model holds |
| 1 — Living registry (30 days) | Components 1, 2, 5, 6. Nightly ingest, drift events, licence gate, routing over CSVs | 3–4 weeks, one engineer | Freshness is cheap when the schema is right |
| 2 — Evaluated catalogue (90 days) | Components 3, 4, 7 for the 20 agent-skill repos only | 8–12 weeks, one engineer plus a security reviewer | Sandboxed evaluation is feasible and differentiating |
| 3 — Agent surface (120 days) | Component 8: read-only MCP + CLI over the registry | 2–3 weeks | Agents will use a constrained catalogue |
| 4 — Operated product | Components 9, 10: SLOs, review queue, adoption instrumentation | ongoing | Someone will pay to stop curating this themselves |

## Cost, honestly

GitHub API at 300 repositories nightly is negligible. The real cost is **human review**: component 3 at ~2 minutes per repository and component 7 at ~1 hour per agent skill. For 280 repositories that is roughly 10 hours to re-confirm the corpus, and 20 hours to evaluate the twenty agent skills once. Recurring: an hour a week to work the drift queue. If that hour is not funded, phases 2–4 do not happen and the product is phase 1 forever.

## Why you might not build it

- **The corpus is small.** A few hundred unique repositories is a well-curated file. A platform earns its keep at thousands of entries with multiple consumers, not hundreds with one.
- **The differentiation is the evaluation, not the index.** If you will not run component 7, you are competing with GitHub search and losing.
- **Curation is a service, not a launch.** The failure mode of every "awesome" list is a burst of energy followed by a two-year gap. If nobody owns the drift queue, this directory is better *as a dated document* than as a dead product.

## What I would do first

Ship phase 1 only, with the drift events visible in public. A catalogue that announces its own decay — "this row's last push was 14 months ago, its licence is unclear, nobody has re-checked it since 2026-12-10" — is more trustworthy than one that pretends to be current. That honesty is the product.

← [Directory index](README.md) · [Registry schema](registry.csv) · [Acceptance standards](ACCEPTANCE.md)
