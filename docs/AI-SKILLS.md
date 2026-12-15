# Every skill this app needs, and what each one means here

Three layers, deliberately different:

| Layer | Where | What it is | Count |
|---|---|---|---|
| **Domain masters** | `skills/<domain>/SKILL.md` | How a discipline works in general, synthesised from public agent skills and vendored (MIT only) beside them | 13 domains, 103 sources |
| **App atlas** | `skills/atlas/<slug>/SKILL.md` | What that discipline means *in this repository*: files, commands, invariants, gates, anti-patterns, and twelve verified repositories to learn from | **23 skills, 276 source citations** |
| **Learning paths** | `planner/data/ai-skills.csv` | Which repositories teach each AI skill, with hours and prerequisites, used by the planner's skill generator | 50 skills, 463 repos (7–10 each) |

The atlas is generated from `tools/atlas_source.py` by `python3 tools/build_atlas.py` and checked in
CI. Every claim in it is tested: `app/tests/test_skill_atlas.py` proves the sources exist in the
catalogue with the licence and date shown, that every referenced file exists, that every gate command
resolves, and that the output is reproducible.

## The competency map

### Product and strategy

| Skill | Protects | Evidence it is real here |
|---|---|---|
| [`product-discovery-and-scope`](../skills/atlas/product-discovery-and-scope/SKILL.md) | Scope, user stories, acceptance, non-goals | `app-planning/` 72 areas; plan versions and diffs in `planner/` |
| [`analytics-without-surveillance`](../skills/atlas/analytics-without-surveillance/SKILL.md) | Measurement that does not become tracking | No analytics in the bundle; server-side `store.event` only |

### Design, content and access

| Skill | Protects | Evidence |
|---|---|---|
| [`ux-flows-and-states`](../skills/atlas/ux-flows-and-states/SKILL.md) | Empty/loading/error/return states, no dead ends | SPA toasts, 401 redirect, return-to-destination, prerendered twins |
| [`accessibility-conformance`](../skills/atlas/accessibility-conformance/SKILL.md) | WCAG 2.2 AA on both surfaces | Skip link, focus move, `aria-live`, axe job |
| [`localization-and-i18n`](../skills/atlas/localization-and-i18n/SKILL.md) | 501 keys, no concatenation, no machine-translated content | `app/i18n.js`, `app/lang.js`, `docs/I18N.md` |
| [`support-and-documentation`](../skills/atlas/support-and-documentation/SKILL.md) | Answers where the question is asked | `/faq/` generated with matching `FAQPage` |

### Client and mobile

| Skill | Protects | Evidence |
|---|---|---|
| [`frontend-performance`](../skills/atlas/frontend-performance/SKILL.md) | Budgets, no framework, no third parties | `lighthouserc.json`, CSP, stamped assets |
| [`offline-first-pwa`](../skills/atlas/offline-first-pwa/SKILL.md) | Offline correctness and honest staleness | `app/sw.js`, precache, update bar, verified dates |
| [`android-release`](../skills/atlas/android-release/SKILL.md) | API 36 target, signing, WebView realities | `app/android/variables.gradle`, `docs/APK-RELEASE.md`, CI assertion |

### Server, data and money

| Skill | Protects | Evidence |
|---|---|---|
| [`api-contract-design`](../skills/atlas/api-contract-design/SKILL.md) | Explicit methods, honest codes, one error shape | Regex router in `planner/product/`, `HttpError` |
| [`data-persistence-and-backup`](../skills/atlas/data-persistence-and-backup/SKILL.md) | Migrations, exports, restorable backups | `planner/product/db.py`, `deploy/planner-backup.sh`, restore drill |
| [`payments-and-subscriptions`](../skills/atlas/payments-and-subscriptions/SKILL.md) | Entitlements that follow the money | `planner/product/billing.py`, signed webhooks, refunds |
| [`security-hardening`](../skills/atlas/security-hardening/SKILL.md) | Sessions, headers, authz, supply chain | `planner/security.py`, `directory/audit/`, origin check |
| [`privacy-and-data-protection`](../skills/atlas/privacy-and-data-protection/SKILL.md) | Least data, export, deletion, true policy text | Export/delete endpoints, `tools/legal.py` |
| [`licensing-and-attribution`](../skills/atlas/licensing-and-attribution/SKILL.md) | MIT code, CC BY 4.0 docs, visible source licences | `LICENSE`, `LICENSE-docs`, `THIRD-PARTY-NOTICES.md` |
| [`content-curation-and-verification`](../skills/atlas/content-curation-and-verification/SKILL.md) | Dated, verified rows; drift made visible | `directory/verify.py`, 45-day freshness warning |

### Quality, release and operations

| Skill | Protects | Evidence |
|---|---|---|
| [`testing-strategy`](../skills/atlas/testing-strategy/SKILL.md) | The right test at the right layer | 4 Python suites, jsdom UI, prerender output tests |
| [`release-engineering`](../skills/atlas/release-engineering/SKILL.md) | Reproducible builds, tags, rollback | `--check` generators, 6 workflows, `vercel_build.sh` |
| [`observability-and-incidents`](../skills/atlas/observability-and-incidents/SKILL.md) | Health, alerts on symptoms, postmortems | `/api/health`, `HEAD`, `docs/OPERATIONS.md` |

### Growth and discovery

| Skill | Protects | Evidence |
|---|---|---|
| [`seo-aeo-and-structured-data`](../skills/atlas/seo-aeo-and-structured-data/SKILL.md) | Real URLs, honest markup, citations | 423 pages, `llms.txt`, sitemap, feed, JSON-LD |
| [`growth-and-store-listing`](../skills/atlas/growth-and-store-listing/SKILL.md) | Truthful listing, staged launch | `store/listing/`, data safety answers |

### AI and agents

| Skill | Protects | Evidence |
|---|---|---|
| [`ai-feature-engineering`](../skills/atlas/ai-feature-engineering/SKILL.md) | Model where it helps, deterministic fallback | `planner/ai.py`, `compose.py`, `test_ai.py` |
| [`agent-skill-authoring`](../skills/atlas/agent-skill-authoring/SKILL.md) | Skills an agent can execute, with provenance | `skills/`, this atlas, `build_plugin.py` |

## Angles that are not code, and who must sign

Some professional angles cannot be discharged by an agent, and pretending otherwise is how a launch
gets sued. The atlas skills prepare the work; a person signs it.

| Angle | Agent can prepare | A person must decide |
|---|---|---|
| Legal (contracts, terms, entity) | Drafts, clause checklists (`R3`) | Counsel — terms are a contract, not a template |
| Finance and unit economics | Models, cost tables (`S6`, `T12`) | Founder/accountant — tax, revenue recognition |
| Regulatory (sector, medical, minors) | Gap analysis (`R4`, `R10`) | Compliance lead — market-specific obligations |
| Insurance and liability | Risk register (`R11`) | Broker — cover is a contract |
| Hiring and team design | Role definitions (`D1`) | Founder — people are not a checklist |
| Sales and partnerships | Pitch and pricing drafts (`S5`, `F6`) | Founder — commitments bind the company |
| Clinical or safety-critical review | Hazard prompts (`R6`) | Qualified reviewer — not automatable |

## "Totally free" — what is actually free

Free and sufficient today: Python 3.12, Node 22, SQLite, Git, GitHub (public repo + Actions minutes),
Vercel/Cloudflare free tiers for the static bundle, Stripe **test mode**, local SMTP capture, Play
Console **internal/closed testing** (the app itself), Lighthouse, axe, Playwright, SQLite backups via
`sqlite3 .backup`, and every generator in this repository.

Not free, and no architecture avoids it if you want the corresponding outcome:

| Cost | Why it exists | Cheapest honest path |
|---|---|---|
| Domain name (~$10–15/year) | Canonicals, sitemap, email, trust | One `.com` or `.dev`; without it the site runs on a host subdomain with relative canonicals |
| Google Play registration ($25 once) | Publishing an Android app | Ship the PWA instead; sideload the APK for personal use |
| Apple Developer ($99/year) | iOS App Store | Do not ship iOS; the PWA installs on iOS today |
| Transaction fees (~2.9% + 30¢) | Taking card payments | Keep Pro optional; free tier is complete |
| SMTP beyond free tier | Verification and reset mail at volume | Any free transactional tier covers early volume; the outbox fallback is local-only |
| Your time | Everything above | The micro-steps in `docs/PRODUCTION-READINESS.md` |

## How the "ten repositories per skill" requirement is met

For each of the 23 atlas skills, the generator selects **twelve** rows from that skill's capability
pack, ranked by keyword fit, quality signal and maintenance state. Every row is a repository that
passed `directory/verify.py`: it exists, its licence is recorded, it is dated, and it is reachable.

That gives 276 source citations across **248 distinct repositories**, all verifiable in
`app/data/catalogue.json`, all with licence class, state and verification date shown in the table.
`python3 tools/vendor_atlas_sources.py --all` copies their READMEs to `.atlas-sources/` (git-ignored,
provenance header with licence and commit) so an agent can read the originals in a session; 28 rows
whose licence is unclear or absent are cited but never copied. The pipeline deliberately does **not** paste twelve
repositories' prose into one file: that is a licence problem and a document nobody can follow. It
cites each source, says what it is, and keeps the distillation in the procedure — while the domain
masters keep their MIT-only vendored originals in `skills/<domain>/sources/` for depth.

The harmonisation rule, applied to every skill: **merge procedures, not prose**. The best checklist
from each source becomes a step; the rest becomes a citation. Then tailor last — replace generic
advice with this repository's files, commands and invariants, which is what makes an agent useful
rather than well-read.

## What the app still lacks, by skill

Honest register as of `2026-12-13`; the code-level items are the next work, the rest need an owner.

| Gap | Skill | Kind | Status |
|---|---|---|---|
| Billing customer portal returns 501 — no invoices, card updates or cancellation UI | payments | Code + Stripe key | Endpoint stubbed; needs a live/test key and a portal configuration |
| Sessions could not be listed or revoked individually | security | Code | **Fixed**: `GET/DELETE /api/account/sessions`, `revoke-others`, UI on the account page; the listing shows no token |
| No 2FA/TOTP for accounts | security | Code | Not built |
| Product server had no `robots.txt`, `sitemap.xml`, canonical or structured data | seo-aeo | Code | **Fixed**: both files are served, the shell carries canonical, robots, OG and `WebApplication` JSON-LD; only `/` is a real URL, so only `/` is in the sitemap |
| Planner UI has no automated accessibility run | accessibility | Code | Manual only today |
| No load test for the planner API | observability | Code | **Fixed**: `tools/loadtest.py` (stdlib, p50/p95, exit code on 5xx or budget) |
| Rate limits were in-memory, so a second worker multiplied them | security/release | Code | **Fixed**: one SQLite sliding window shared by every worker; a restart no longer resets it |
| No SMTP retry/bounce handling; a failed send is logged only | support | Code | Outbox/error is recorded |
| No moderation/abuse console for comments and shares | privacy/security | Code | Not built |
| Android has no instrumentation tests; WebView paths are device-manual | android-release | Owner/device | Documented |
| Backups are scripted, not scheduled | data | Owner | `deploy/planner-backup.sh` + cron |
| Uptime monitor and alert channel are not configured | observability | Owner | `/api/health` is ready |
| Domain, Search Console, Bing, Play Console, keystore, SMTP, Stripe live | several | Owner | `docs/PRODUCTION-READINESS.md` |
| Legal mailboxes are placeholders | legal/privacy | Owner | `privacy@your-domain.example` |

## Verify all of it

```console
python3 tools/build_atlas.py --check          # 23 skills, 25 files
python3 -m unittest app.tests.test_skill_atlas # 9 tests: sources, paths, gates, reproducibility
python3 tools/build_plugin.py --check          # the 13 domain masters still package
python3 -m unittest discover -s app/tests -t . # 67 tests including the atlas
```
