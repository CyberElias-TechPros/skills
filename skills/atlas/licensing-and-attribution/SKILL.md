---
name: licensing-and-attribution
description: Keep the repository's own licensing coherent (MIT code, CC BY 4.0 docs and data) and keep every listed repository's licence visible where a reader decides… Use when working on PRIV-20 concerns in the Skills Directory repository; 12 verified sources, this app's gates and its anti-patterns.
license: CC-BY-4.0
version: "1.0.0"
metadata:
  pack: PRIV-20
  areas: R5
  domain-master: skills/privacy-legal-compliance/SKILL.md
---

# Licensing, attribution and third-party notices

Keep the repository's own licensing coherent (MIT code, CC BY 4.0 docs and data) and keep every listed repository's licence visible where a reader decides to use it.

## When to use this

- Adding a dependency, a vendored skill or a copied paragraph.
- Publishing a new page, pack or derived dataset.
- A licence class in the catalogue changes.

## What this app already does

- `LICENSE` is MIT for code; `LICENSE-docs` is CC BY 4.0 for prose, playbooks, skill content and catalogue data; `THIRD-PARTY-NOTICES.md` lists what is vendored.
- The catalogue records GitHub's reported licence and a class (permissive, weak, strong, unclear, absent, docs); `unclear` and `absent` rows must never be presented as reusable.
- Vendored skills under `skills/<domain>/sources/` carry a provenance header; the curators copied only MIT content and cited the rest.

## Procedure

1. Identify the licence of anything you copy before you copy it; if there is none, cite and link instead.
2. Keep the attribution with the copy: author, source URL, commit, licence.
3. Separate code (MIT) from prose and data (CC BY 4.0) in anything you publish.
4. Update `THIRD-PARTY-NOTICES.md` in the same pull request as the vendored file.
5. Check the row's licence class before recommending reuse in copy or UI.
6. Never relicense someone else's work by omission.

## Gates — none of these may fail

```console
python3 tools/build_atlas.py --check
python3 tools/build_plugin.py --check
```

## Anti-patterns in this app

- 'Public on GitHub' treated as 'free to copy'.
- A vendored file with the licence header stripped.
- Recommending a NOASSERTION row as a drop-in dependency.

## Sources — 12 verified repositories

| Repository | Licence | State | Verified | What it is |
|---|---|---|---|---|
| [`open-policy-agent/opa`](https://github.com/open-policy-agent/opa) | Apache-2.0 (permissive) | active | 2026-12-10 | Open Policy Agent (OPA) is an open source, general-purpose policy engine. |
| [`bridgecrewio/checkov`](https://github.com/bridgecrewio/checkov) | Apache-2.0 (permissive) | active | 2026-12-10 | Prevent cloud misconfigurations and find vulnerabilities during build-time in infrastructure as code,… |
| [`arx-deidentifier/arx`](https://github.com/arx-deidentifier/arx) | Apache-2.0 (permissive) | active | 2026-12-10 | ARX is a comprehensive open source data anonymization tool aiming to provide scalability and usability. It… |
| [`getprobo/probo`](https://github.com/getprobo/probo) | MIT (permissive) | active | 2026-12-10 | Open source solutions for SOC2, GDPR, and ISO27001 |
| [`datahub-project/datahub`](https://github.com/datahub-project/datahub) | Apache-2.0 (permissive) | active | 2026-12-10 | The Context Platform for your Data and AI Stack |
| [`open-metadata/OpenMetadata`](https://github.com/open-metadata/OpenMetadata) | Apache-2.0 (permissive) | active | 2026-12-10 | The Open Context Layer for Data and AI , OpenMetadata is the open platform for building trusted data context… |
| [`microsoft/presidio`](https://github.com/microsoft/presidio) | MIT (permissive) | active | 2026-12-10 | An open-source framework for detecting, redacting, masking, and anonymizing sensitive data (PII) across text,… |
| [`trufflesecurity/trufflehog`](https://github.com/trufflesecurity/trufflehog) | AGPL-3.0 (strong) | active | 2026-12-10 | Find, verify, and analyze leaked credentials |
| [`orestbida/cookieconsent`](https://github.com/orestbida/cookieconsent) | MIT (permissive) | active | 2026-12-10 | :cookie: Simple cross-browser cookie-consent plugin written in vanilla js |
| [`osano/cookieconsent`](https://github.com/osano/cookieconsent) | MIT (permissive) | active | 2026-12-10 | A free solution to the EU, GDPR, and California Cookie Laws |
| [`OpenLineage/OpenLineage`](https://github.com/OpenLineage/OpenLineage) | Apache-2.0 (permissive) | active | 2026-12-10 | An Open Standard for lineage metadata collection |
| [`privacyguides/privacyguides.org`](https://github.com/privacyguides/privacyguides.org) | CC-BY-SA-4.0 (docs) | active | 2026-12-10 | Protect your data against global mass surveillance programs. |

These are catalogue rows verified on 2026-12-10; the licence shown is what GitHub reports. Read a licence before copying code, and prefer the repository's own documentation over any summary. The generic method for this discipline is [`skills/privacy-legal-compliance/SKILL.md`](../../privacy-legal-compliance/SKILL.md); this file is the app-specific procedure derived from it and from these sources.

---

Generated by `tools/build_atlas.py` from `tools/atlas_source.py` and `app/data/catalogue.json`. Do not edit by hand.
