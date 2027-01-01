---
name: privacy-legal-compliance
description: Use when handling personal data or legal obligations — lawful bases, data subject rights, GDPR and sector compliance, contracts and NDAs, retention and records. Synthesised from five agent skills on GDPR handling, audit preparation, general counsel practice and legal-compliance mapping.
license: CC-BY-4.0
version: "1.0.0"
---

# Privacy, legal and compliance — master skill

Two disciplines that share a failure mode: paperwork that describes a product the company no longer
runs. This skill keeps obligations tied to actual data flows and actual promises.

## When to use this

- Adding any new category of personal data, vendor or market.
- Before launch in a new jurisdiction.
- Reviewing a contract, an NDA, a DPA or published terms.
- Preparing for an audit, a DSAR, or a breach.

## Data map first, notice second

1. **Draw the flow**: collection point → storage → processing → sharing → deletion.
2. **For each hop**, record the lawful basis, the retention period and who can access it.
3. **Only then write the notice** — from the map, not from a template.
4. **Re-map on every new data category, vendor or feature.** A notice older than the product is a
   liability.

## Lawful bases

| Basis | Use when | Cost |
| --- | --- | --- |
| Contract | Processing is necessary to deliver what the user bought | Narrow; cannot cover marketing |
| Consent | Genuinely optional, freely given, withdrawable | Must be as easy to refuse as accept |
| Legitimate interests | Necessary, balanced, documented | Requires an assessment you can defend |
| Legal obligation | Retention, tax, AML, safety | Must cite the obligation |
| Vital interests | Emergency | Rare, narrow |

Consent is not the universal answer: using it where the processing is actually necessary creates a
right to withdraw that you cannot honour.

## Data subject rights, operationally

- **Access and portability**: export in a structured, common format within the statutory window.
- **Erasure**: delete from primary, replicas, backups (as they roll), logs, analytics, caches and
  processors; record the evidence.
- **Rectification**: correct in the source of truth, then propagate.
- **Objection/restriction**: honour in the processing layer, not just in a spreadsheet.
- Verify identity proportionately; log every request and its resolution.

## DPIAs and risk

Run one when processing is likely high-risk: large-scale sensitive data, systematic monitoring,
profiling with legal effect, children, or new technology.

Contents: what and why, necessity and proportionality, risks to individuals, mitigations, residual
risk and who accepted it, consultation if required.

## Contracts

- **Every contract has an exit**: term, termination, notice, data return and deletion.
- **DPA for every processor** before data flows; know the subprocessor chain.
- **NDAs** protect information, not ideas; scope, term and carve-outs (prior knowledge, public domain,
  independently developed).
- **Terms of service must match the product**: pricing, refunds, cancellations, acceptable use and
  suspension, all consistent with what the UI does.
- **Liability caps and indemnities** are commercial decisions, not boilerplate.
- Keep a contract register with renewal dates and owners; unreviewed auto-renewal is a finding.

## Retention and records

- Retention is a schedule, enforced by a job, per data category — not a policy sentence.
- Reconcile statutory retention (tax, employment, health, financial) against deletion promises, and
  say so in the notice.
- Records of processing, DPIAs, consent records and deletion evidence form the evidence store.
- Audit logs for privileged access are themselves personal data: retain, restrict, and disclose in
  the notice.

## Regimes to check per market

GDPR / UK GDPR · Nigeria NDPA · CCPA/CPRA and state laws · LGPD · POPIA · sector rules (HIPAA, FCA,
PCI DSS, FERPA) · accessibility law · AI-specific rules · children's data rules. **Confirm
applicability with counsel for each launch market** — this skill is a checklist, not an opinion.

## Anti-patterns

- Notice copied from a competitor.
- Consent banner that pre-selects everything.
- Deletion that misses backups, logs and vendors.
- Retention policy with no enforcement.
- DPA signed after the integration shipped.
- "Legitimate interests" used as a magic word without an assessment.

## Verification

- [ ] Data flow map current, with lawful basis and retention per hop
- [ ] Notice matches the map and the product's actual behaviour
- [ ] Consent captured, logged and withdrawable
- [ ] DSAR and erasure demonstrated end to end, with evidence
- [ ] Processor list published; DPAs signed; transfers documented
- [ ] Contract register with renewals and exit terms
- [ ] Retention jobs running; statutory conflicts reconciled
- [ ] Breach plan with notification timelines and a named owner
- [ ] Regime register complete for launch markets

## What the merge took from where

- **GDPR data handling, categories and legal bases** — wshobson/agents.
- **GDPR audit preparation** — Alireza Rezvani's compliance OS.
- **General counsel practice** — Alireza Rezvani's C-level advisor.
- **Contract and NDA review workflow** — evolsb's legal skill.
- **Legal-compliance mapping for accessibility obligations** — Community-Access.
- **Added here** — the map-before-notice rule, the rights-operations section and the retention
  reconciliation.

## Sources

| Source repository | Original skill | Stars | Licence | Vendored copy |
| --- | --- | --- | --- | --- |
| [wshobson/agents](https://github.com/wshobson/agents) | `plugins/hr-legal-compliance/skills/gdpr-data-handling/SKILL.md` | 43392 | MIT | `sources/wshobson--plugins-hr-legal-compliance-gdpr-data-handling.md` |
| [alirezarezvani/claude-skills](https://github.com/alirezarezvani/claude-skills) | `compliance-os/skills/gdpr-audit-prep/SKILL.md` | 31112 | MIT | `sources/alirezarezvani--compliance-os-gdpr-audit-prep.md` |
| [alirezarezvani/claude-skills](https://github.com/alirezarezvani/claude-skills) | `c-level-advisor/general-counsel-advisor/skills/general-counsel-advisor/SKILL.md` | 31112 | MIT | `sources/alirezarezvani--c-level-advisor-general-counsel-advisor-general-counsel-advisor.md` |
| [evolsb/claude-legal-skill](https://github.com/evolsb/claude-legal-skill) | `skill.md` | 530 | MIT | `sources/evolsb--skill-md.md` |
| [Community-Access/accessibility-agents](https://github.com/Community-Access/accessibility-agents) | `skills/kb-legal-compliance-mapping/SKILL.md` | 470 | MIT | `sources/community-access--kb-legal-compliance-mapping.md` |

All sources are MIT licensed; full text and copyright notices in [`/THIRD-PARTY-NOTICES.md`](../../THIRD-PARTY-NOTICES.md).

---

## Repository pack (PRIV-20) — verified 2027-01-01

Twenty links, chosen by hand and checked on the date above. They are pointers, not endorsements: nothing here was executed, and no licence assumption is safe until you read the repository's own file.

| # | Repository | What it is | Licence | State |
|---|---|---|---|---|
| 1 | [GDPR-Developer-Guide](https://github.com/LINCnil/GDPR-Developer-Guide) | Professional playbook | GPL-3.0 | dormant |
| 2 | [gdpr-checklist](https://github.com/privacyradius/gdpr-checklist) | Professional playbook | NOASSERTION | dormant |
| 3 | [presidio](https://github.com/microsoft/presidio) | Testing / evaluation tool | MIT | active |
| 4 | [cookieconsent](https://github.com/orestbida/cookieconsent) | Framework / library | MIT | active |
| 5 | [probo](https://github.com/getprobo/probo) | Framework / library | MIT | active |
| 6 | [trufflehog](https://github.com/trufflesecurity/trufflehog) | Testing / evaluation tool | AGPL-3.0 | active |
| 7 | [OpenMetadata](https://github.com/open-metadata/OpenMetadata) | Framework / library | Apache-2.0 | active |
| 8 | [datahub](https://github.com/datahub-project/datahub) | Framework / library | Apache-2.0 | active |
| 9 | [opa](https://github.com/open-policy-agent/opa) | Framework / library | Apache-2.0 | active |
| 10 | [checkov](https://github.com/bridgecrewio/checkov) | Testing / evaluation tool | Apache-2.0 | active |
| 11 | [privacyguides.org](https://github.com/privacyguides/privacyguides.org) | Professional playbook | CC-BY-SA-4.0 | active |
| 12 | [cookieconsent](https://github.com/osano/cookieconsent) | Framework / library | MIT | active |
| 13 | [OpenLineage](https://github.com/OpenLineage/OpenLineage) | Framework / library | Apache-2.0 | active |
| 14 | [databunker](https://github.com/securitybunker/databunker) | Framework / library | MIT | active |
| 15 | [arx](https://github.com/arx-deidentifier/arx) | Testing / evaluation tool | Apache-2.0 | active |
| 16 | [opendp](https://github.com/opendp/opendp) | Framework / library | MIT | active |
| 17 | [klaro](https://github.com/KIProtect/klaro) | Framework / library | NOASSERTION | dormant |
| 18 | [fides](https://github.com/ethyca/fides) | Framework / library | Apache-2.0 | archived |
| 19 | [tosdr.org](https://github.com/tosdr/tosdr.org) | Professional playbook | AGPL-3.0 | archived |
| 20 | [privacy-sandbox-dev-support](https://github.com/privacysandbox/privacy-sandbox-dev-support) | Framework / library | Apache-2.0 | archived |

Roles that draw on this pack: `C9` `L1` `L2` `L3` `L4` `L6` `L7` `E6` `G1` `H4`.

Ask the whole directory with `skillrouter ask "…"`, or call the `search_repositories` MCP tool.
