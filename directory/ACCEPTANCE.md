# Repository acceptance standards

A repository enters a pack only if it clears all five gates. The gates are ordered by cost: the cheap ones first, so a bad candidate fails fast.

## Gate 1 — It resolves

The GitHub URL returns a repository, not an organisation, a moved project or a 404. `verification.csv` records the check for every slot. All 280 slots resolved on 2026-12-10 after 10 draft slots were replaced (four were organisation links, six were dead or renamed).

## Gate 2 — It is what it claims to be

The repository's primary artefact matches the pack. An `aweseome-*` link list does not qualify as a test tool; a framework does not qualify as a playbook. Every row carries a **resource-type label** from the taxonomy below, and the label is the reason the row is in *this* part of the directory.

## Gate 3 — Its licence is legible

| Class | Meaning here |
|---|---|
| permissive | MIT, Apache-2.0, BSD, ISC, MPL, CC0 — copy with attribution |
| docs-cc | CC-BY — documentation may be adapted with attribution |
| weak-copyleft | MPL, LGPL, EPL — file-level obligations |
| strong-copyleft | GPL, AGPL — distribution (and network use, for AGPL) triggers obligations |
| source-available | BUSL, SSPL, Elastic — read the additional terms; often not open source |
| absent | no licence file — read and cite, do not copy |
| unclear | GitHub could not classify the file |

Absent and unclear licences do not disqualify a repository from being *listed*. They disqualify it from being *copied*, and they cost it a point in the quality score.

## Gate 4 — It is alive or honestly dead

`active` = pushed within the last two calendar years. `dormant` = older. `archived` = GitHub marks it read-only. Dormant and archived repositories stay when they are canonical (a standard, a reference implementation). They are marked ⚠ in every table rather than quietly dropped or quietly promoted.

## Gate 5 — It adds something the pack does not already have

No two rows in the same pack may do the same job. Cross-pack duplication is allowed and flagged: the same project can genuinely serve product discovery and growth. Same-pack duplication is a curation failure.

## The resource-type taxonomy

| Type | What it is | How you use it |
|---|---|---|
| Agent skill | A packaged instruction set for a coding or knowledge agent (`SKILL.md` and friends) | Install into an agent, after reading its scripts |
| Framework / library | Code you depend on | Add it, pin it, scan it |
| Reference implementation | Working code you read to learn the shape of a solution | Read, then write your own |
| Testing / evaluation tool | Something that answers pass/fail | Wire into CI and gate on it |
| Professional playbook | Standards, checklists, guides, curated practice | Read once, keep as a checklist |
| Curated catalogue | A maintained list of other resources | Use to discover; verify each entry yourself |

**The sixth type is an addition, and it is deliberate.** The five-type taxonomy in the brief had no home for link lists, and forcing `awesome-*` repositories into "reference implementation" would have been a lie about what they are. They are catalogues of other people's work; they are useful, and they are not implementations.

## What is checked beyond the five gates

Two further passes run over the corpus and write their evidence to [`audit/`](audit/README.md):

| Pass | Scope | Produces |
|---|---|---|
| Hygiene, from the GitHub API | all 267 repositories | `SECURITY.md` present, dependabot config, GitHub Actions workflow count, lockfile type |
| Static risk scan | 27 agent-skill repositories, 7.1M lines | 18 pattern rules plus `ruff --select S`, every hit triaged as detector, test fixture, instruction or executable |

The result feeds the `security_assessment` field of every row, so the column is evidence rather than a label.

## What is still *not* checked

**No repository was executed.** Nothing was installed, served or run, so nothing here is a reproduction of a defect. **Python dependency advisories were not checked** — no advisory service was reachable for the `pyproject` dependencies of the scanned repositories; `npm audit` did cover the six that ship a lockfile (1,295 production dependencies, zero known advisories). **36 TypeScript files would not parse**, so they are a coverage gap rather than linted. **240 repositories have no code scan at all**, only the four hygiene facts. And **the accuracy of each repository's own claims was not tested**: a `quality_score` of 5 means 'widely adopted, recently maintained, clearly licensed' — nothing more.

← [Directory index](README.md) · [Verification data](verification.csv) · [Audit](audit/FINDINGS.md)
