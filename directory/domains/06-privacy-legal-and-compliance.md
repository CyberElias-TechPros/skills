# Privacy, legal and compliance — 20 repositories

*Pack `PRIV-20` · verified 2027-01-01 · 20 slots · 20 unique repositories*

**What this pack is for.** Map personal data, implement consent and retention, run DPIAs, and keep policy enforceable.

**Who draws on it.** L1 L2 L3 L6 L7 G1 C9 E6

| # | Repository | Type | Q | Stars | Licence | Last push | What it contributes (repository's own summary) |
|---|---|---|---:|---:|---|---|---|
| 1 | [LINCnil/GDPR-Developer-Guide](https://github.com/LINCnil/GDPR-Developer-Guide) ⚠ | Professional playbook | 3 | 363 | GPL-3.0 | 2022-12-08 | The CNIL publishes a GDPR guide for developers |
| 2 | [privacyradius/gdpr-checklist](https://github.com/privacyradius/gdpr-checklist) ⚠ | Professional playbook | 1 | 782 | NOASSERTION (unclear) | 2023-09-12 | The GDPR Checklist |
| 3 | [microsoft/presidio](https://github.com/microsoft/presidio) | Testing / evaluation tool | 4 | 12,985 | MIT | 2026-12-31 | An open-source framework for detecting, redacting, masking, and anonymizing sensitive data (PII) across … |
| 4 | [orestbida/cookieconsent](https://github.com/orestbida/cookieconsent) | Framework / library | 3 | 5,835 | MIT | 2026-12-05 | :cookie: Simple cross-browser cookie-consent plugin written in vanilla js |
| 5 | [getprobo/probo](https://github.com/getprobo/probo) | Framework / library | 2 | 1,626 | MIT | 2026-12-31 | Open source solutions for SOC2, GDPR, and ISO27001 |
| 6 | [trufflesecurity/trufflehog](https://github.com/trufflesecurity/trufflehog) | Testing / evaluation tool | 4 | 30,474 | AGPL-3.0 | 2026-12-31 | Find, verify, and analyze leaked credentials |
| 7 | [open-metadata/OpenMetadata](https://github.com/open-metadata/OpenMetadata) | Framework / library | 4 | 16,226 | Apache-2.0 | 2027-01-01 | The Open Context Layer for Data and AI , OpenMetadata is the open platform for building trusted data context … |
| 8 | [datahub-project/datahub](https://github.com/datahub-project/datahub) | Framework / library | 4 | 13,179 | Apache-2.0 | 2027-01-01 | The Context Platform for your Data and AI Stack |
| 9 | [open-policy-agent/opa](https://github.com/open-policy-agent/opa) | Framework / library | 4 | 12,671 | Apache-2.0 | 2027-01-01 | Open Policy Agent (OPA) is an open source, general-purpose policy engine. |
| 10 | [bridgecrewio/checkov](https://github.com/bridgecrewio/checkov) | Testing / evaluation tool | 3 | 9,264 | Apache-2.0 | 2026-12-28 | Prevent cloud misconfigurations and find vulnerabilities during build-time in infrastructure as code, … |
| 11 | [privacyguides/privacyguides.org](https://github.com/privacyguides/privacyguides.org) | Professional playbook | 3 | 4,441 | CC-BY-SA-4.0 | 2026-12-26 | Protect your data against global mass surveillance programs. |
| 12 | [osano/cookieconsent](https://github.com/osano/cookieconsent) | Framework / library | 3 | 3,590 | MIT | 2026-12-02 | A free solution to the EU, GDPR, and California Cookie Laws |
| 13 | [OpenLineage/OpenLineage](https://github.com/OpenLineage/OpenLineage) | Framework / library | 3 | 2,844 | Apache-2.0 | 2026-12-31 | An Open Standard for lineage metadata collection |
| 14 | [securitybunker/databunker](https://github.com/securitybunker/databunker) | Framework / library | 2 | 1,505 | MIT | 2026-12-24 | Secure Vault for Customer PII/PHI/PCI/KYC Records |
| 15 | [arx-deidentifier/arx](https://github.com/arx-deidentifier/arx) | Testing / evaluation tool | 2 | 742 | Apache-2.0 | 2026-12-25 | ARX is a comprehensive open source data anonymization tool aiming to provide scalability and usability. It … |
| 16 | [opendp/opendp](https://github.com/opendp/opendp) | Framework / library | 2 | 458 | MIT | 2026-12-27 | The core library of differential privacy algorithms powering the OpenDP Project. |
| 17 | [KIProtect/klaro](https://github.com/KIProtect/klaro) ⚠ | Framework / library | 1 | 1,539 | NOASSERTION (unclear) | 2025-03-27 | Klaro Privacy Manager. An open-source, privacy-friendly & compliant consent manager for your website. |
| 18 | [ethyca/fides](https://github.com/ethyca/fides) ⚠ | Framework / library | 1 | 484 | Apache-2.0 | 2026-08-06 | The Privacy Engineering & Compliance Framework |
| 19 | [tosdr/tosdr.org](https://github.com/tosdr/tosdr.org) ⚠ | Professional playbook | 1 | 454 | AGPL-3.0 | 2021-01-09 | ARCHIVED Source code for tosdr.org |
| 20 | [privacysandbox/privacy-sandbox-dev-support](https://github.com/privacysandbox/privacy-sandbox-dev-support) ⚠ | Framework / library | 1 | 310 | Apache-2.0 | 2025-10-27 | Discuss your Privacy Sandbox developer questions with the Chrome team. |

## Regulatory context — read this before the tooling

Two regimes bind a product that serves Nigerian users and European users, and they are not interchangeable:

- **GDPR (EU 2016/679)** — lawful basis, data subject rights with one-month response windows, DPIA for high-risk processing, 72-hour breach notification, records of processing, and a transfer mechanism (adequacy decision, SCCs, or the Data Privacy Framework) for data leaving the EEA.
- **Nigeria Data Protection Act 2023 (NDPA)** — the Nigeria Data Protection Commission as regulator; lawful basis and consent conditions; data subject rights; records of processing and designated data protection officers for controllers of major importance; cross-border transfer on an adequacy or safeguard basis; and its own breach notification duty. The NDPA is modelled on the GDPR but it is **not** the GDPR: thresholds, notification windows, registration duties and enforcement differ. Implementing one does not satisfy the other.

What the twenty repositories give you: consent capture, data discovery and de-identification, lineage, policy-as-code and audit tooling. What they cannot give you: a lawful basis, a signed transfer mechanism, a DPIA conclusion, or a defensible reading of either statute.

**Nothing in this pack is legal advice, and it is not a substitute for a qualified data protection lawyer or DPO in either jurisdiction.** A control can be implemented and still be unlawful; that determination is a legal judgement made on your facts.


**Q** is a 1–5 adoption and maintenance signal computed from stars, last push and licence clarity. It is not a review. **⚠** = archived or dormant at the verification date (the repository still exists and is still readable; it is just not maintained).

## Honest notes on this pack

- **Low adoption signal, Q≤2 (9):** privacyradius/gdpr-checklist, getprobo/probo, securitybunker/databunker, arx-deidentifier/arx, opendp/opendp, KIProtect/klaro, ethyca/fides, tosdr/tosdr.org, privacysandbox/privacy-sandbox-dev-support. Q combines stars, last push and licence clarity, so this flag means one of three things: a narrow audience (standards bodies, specialist tools), a young repository, or a licence GitHub could not classify. None of those is a reason to skip a row without reading it — and none of them is a reason to trust it either.
- **Copyleft (3):** LINCnil/GDPR-Developer-Guide, trufflesecurity/trufflehog, tosdr/tosdr.org. Fine to use and link; the obligations attach if you redistribute modified code or, for AGPL, offer it as a network service.

## How to use the pack

1. Start with rows 1–5. They are hand-picked entry points for this domain, not the most-starred repositories in it. After row 5 the order is by the automated signal.
2. Read the licence column before you copy a line of code. Linking is always safe; copying is not.
3. Take the *practice* from the playbooks, the *mechanism* from the frameworks, and the *pass/fail* from the test tools.

← [Directory index](../README.md) · [All packs](.) · [Roles](../roles/README.md)
