# The app's AI skill atlas

One skill per discipline this application needs to be built, shipped and operated — written for **this repository**: its files, its commands, its failure modes, its gates.

The 13 domain masters in `skills/` explain how each discipline works in general. These files answer the narrower question: what does that discipline mean *here*, and what must an agent do before it touches this code?

23 skills, each with at least 10 verified source repositories from the catalogue (verified 2026-12-10). Everything is generated; edit `tools/atlas_source.py` and run `python3 tools/build_atlas.py`.

| Skill | Pack | Sources | What it protects |
|---|---|---|---|
| [`product-discovery-and-scope`](product-discovery-and-scope/SKILL.md) | PD-20 | 12 | Turn a vague request into a scoped slice with user stories, acceptance criteria, explicit non-goals and a release order  |
| [`ux-flows-and-states`](ux-flows-and-states/SKILL.md) | UX-20 | 12 | Design the whole path — entry, empty, loading, error, success, return — so no user meets a blank screen or an unexplaine |
| [`accessibility-conformance`](accessibility-conformance/SKILL.md) | A11Y-20 | 12 | Make every surface operable without a mouse, comprehensible without sight and stable at 200% zoom — then prove it with a |
| [`frontend-performance`](frontend-performance/SKILL.md) | FE-20 | 12 | Keep the catalogue fast on a mid-range phone on a slow network: small JavaScript, no third-party scripts, explicit dimen |
| [`offline-first-pwa`](offline-first-pwa/SKILL.md) | FE-20 | 12 | Keep the catalogue usable with no network, make staleness visible, and never serve a cached document that lies about its |
| [`android-release`](android-release/SKILL.md) | FE-20 | 12 | Ship a signed Android build that targets the API level Google requires, survives the WebView realities and passes the st |
| [`api-contract-design`](api-contract-design/SKILL.md) | BE-20 | 12 | Keep the planner's HTTP surface predictable: explicit methods, honest status codes, one error shape, and no endpoint wit |
| [`data-persistence-and-backup`](data-persistence-and-backup/SKILL.md) | DATA-20 | 12 | Store the planner's data so it can be migrated forward, backed up and actually restored — with the drill script that pro |
| [`security-hardening`](security-hardening/SKILL.md) | SEC-20 | 12 | Keep the promise that the catalogue is inert and the planner protects its users: no third-party code, no session leaks,  |
| [`privacy-and-data-protection`](privacy-and-data-protection/SKILL.md) | PRIV-20 | 12 | Collect the least data that works, keep it only as long as needed, honour export and deletion, and keep the policy text  |
| [`licensing-and-attribution`](licensing-and-attribution/SKILL.md) | PRIV-20 | 12 | Keep the repository's own licensing coherent (MIT code, CC BY 4.0 docs and data) and keep every listed repository's lice |
| [`payments-and-subscriptions`](payments-and-subscriptions/SKILL.md) | BE-20 | 12 | Take money correctly: web-only checkout, idempotent webhooks, entitlements that follow the truth, and refunds that take  |
| [`testing-strategy`](testing-strategy/SKILL.md) | QA-20 | 12 | Put the cheapest test at the right layer, make failures say what broke, and keep the suite fast enough that people run i |
| [`release-engineering`](release-engineering/SKILL.md) | SRE-20 | 12 | Make every change shippable, reversible and attributable: one command to build, one to verify, a tag and a rollback that |
| [`observability-and-incidents`](observability-and-incidents/SKILL.md) | SRE-20 | 12 | Notice breakage before users report it, tell them the truth during an incident, and leave a written trace that changes t |
| [`seo-aeo-and-structured-data`](seo-aeo-and-structured-data/SKILL.md) | GROWTH-20 | 12 | Make every page findable, quotable and citable: real URLs, honest markup, dates, canonical hosts, and machine-readable f |
| [`growth-and-store-listing`](growth-and-store-listing/SKILL.md) | GROWTH-20 | 12 | Get the app in front of the people who need it: a listing that tells the truth, a launch that is prepared, and channels  |
| [`support-and-documentation`](support-and-documentation/SKILL.md) | SUPPORT-20 | 12 | Answer the same question once, in the product, and make the written record good enough that support is an exception rath |
| [`ai-feature-engineering`](ai-feature-engineering/SKILL.md) | AI-20 | 12 | Use a model where it adds judgement, keep a deterministic path when it fails, and measure quality instead of trusting a  |
| [`agent-skill-authoring`](agent-skill-authoring/SKILL.md) | AGENT-20 | 12 | Turn a discipline into a skill an agent can execute: a trigger, a procedure, the gates, the anti-patterns and the proven |
| [`localization-and-i18n`](localization-and-i18n/SKILL.md) | UX-20 | 12 | Ship an interface that survives translation: externalised strings, no concatenation, locale-aware dates and numbers, and |
| [`content-curation-and-verification`](content-curation-and-verification/SKILL.md) | DATA-20 | 12 | Keep 267 rows true and dated: verify against the source, record what was checked and when, drop what cannot be verified, |
| [`analytics-without-surveillance`](analytics-without-surveillance/SKILL.md) | DATA-20 | 12 | Know whether the app works without putting a tracker on the user: aggregate, server-side and minimal signals, and honest |

## How to use one

Load the skill when its trigger fires, follow the procedure, run every gate before opening a pull request, and read the anti-patterns before arguing with a reviewer. The source table is there for depth: each repository is a place to see the practice in a real codebase, with the licence visible so you know what may be copied.

## Why the sources are repositories, not copied text

A skill is a procedure, not an anthology. Pasting ten repositories' prose into one file produces a document nobody can follow and a licence problem nobody can audit. So the atlas cites each source, states its licence and says what it is, and keeps the distillation in the procedure above. The vendored, MIT-only originals behind the domain masters remain in `skills/*/sources/`.

## Read the sources locally

The atlas cites 248 distinct repositories. To read their READMEs offline, with the licence and commit recorded in each file:

```console
python3 tools/vendor_atlas_sources.py --all
```

This writes `.atlas-sources/<skill>/<owner>--<repo>.md` (git-ignored, about 4 MB). Rows whose licence is `unclear` or `absent` are skipped: they are cited, never copied.

## Check it

```console
python3 tools/build_atlas.py --check
python3 -m unittest app.tests.test_skill_atlas
```
