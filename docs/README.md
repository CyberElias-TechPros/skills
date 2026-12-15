# Where to read what

Six READMEs, one per part of the repository, and they are not interchangeable. Start with the
question you actually have.

| If you want to… | Read | It covers |
|---|---|---|
| Use the thing on the command line | [`../README.md`](../README.md) | Install, the three surfaces (catalogue, planner, skill atlas), regeneration |
| Turn an app idea into a plan | [`../planner/README.md`](../planner/README.md) | The engine, the plan object, the product, sharing, accounts, the skill generator |
| Find which repository to open | [`../router/README.md`](../router/README.md) | `skillrouter ask/role/pack/audit/report`, the ranking method, the MCP server |
| Know what is in the catalogue | [`../directory/README.md`](../directory/README.md) | 13 packs × 20 rows, 53 roles, the verification pipeline, the security audit |
| Read the planning system itself | [`../app-planning/SKILL.md`](../app-planning/SKILL.md) | 72 areas, 85 archetypes, gates, registers, checklists |
| Install the agent skill pack | [`../plugin/README.md`](../plugin/README.md) | 13 skills plus `/skills-directory:ask`, generated and checked in CI |
| Build or run the phone app | [`../app/README.md`](../app/README.md) | The offline PWA, the Capacitor APK build, the ranking-parity tests |
| Know which disciplines the app needs, and what each means here | [`AI-SKILLS.md`](AI-SKILLS.md) | The 23-skill app atlas, the free stack, the harmonisation method and the remaining gaps |
| Keep the catalogue and the planner feeling like one product | [`DESIGN.md`](DESIGN.md) | The one identity, navigation, footer and palette, and how the two deployments link to each other |
| Check every user flow for holes | [`FLOW-AUDIT.md`](FLOW-AUDIT.md) | What was broken, what was fixed and proven by a test, and what still needs an owner or a device |
| Take any of it to production | [`PRODUCTION-READINESS.md`](PRODUCTION-READINESS.md) | Every gate, phase and micro-step from today's state to a live, operable, lawful launch |
| Turn advertising on without breaking the privacy promise | [`ADSENSE.md`](ADSENSE.md) | The switch, the review checklist, the placement policy and what only the owner can do |
| Read the published policies | [`legal/`](legal/) | Privacy (app and product), terms, refunds, accessibility, licences — the text behind `/privacy/` and the rest |
| Judge whether any of this is safe to use | [`../SECURITY.md`](../SECURITY.md) | In scope, out of scope, and how to report a problem |

## The three surfaces, and how they differ

These are easy to confuse, so, plainly:

- **The catalogue** (`directory/`, `router/`) answers *"which repository should I open for this
  job?"* It is a verified, dated list — 1,060 assignments across 13 packs — and its claim is that the
  links are real and the licences are as GitHub reports them.
- **The planner** (`planner/`) answers *"what does this app need, in what order, with what
  evidence?"* It is deterministic, and its claim is that a plan can be diffed, reviewed and gated.
- **The skill generator** (`planner/skills.py`, `tools/ai_skills_source.py`) answers *"what do I need
  to learn to be able to do this?"* It is a path with hours, prerequisites and repositories, and its
  claim is that it fits the hours you actually have and says where the atlas is thin.

None of them is a search engine, a marketplace or a promise of employment. Where they are short, they
say so — see each README's "What it will not do" section.

## Operational notes that do not belong in a feature list

- **Rate limits are per process.** `planner/product/auth.py:RateLimiter` keeps counters in memory, so
  running two processes behind a load balancer multiplies every limit by the number of processes, and
  a restart forgets them. One process is the supported deployment today; a shared counter (Redis, or a
  table) is the change to make before running more than one.
- **The dev billing switch refuses to boot in a deployable environment.** `PLANNER_ALLOW_DEV_BILLING=1`
  with `PLANNER_ENV=production` (or `staging`) exits at startup rather than giving Pro away.
- **The database migrates itself.** `PRAGMA user_version` plus idempotent column checks; see
  [`../planner/README.md`](../planner/README.md#sharing-expiry-and-leaving).
- **The whole loop has a real end-to-end run.** `tools/e2e.py` drives a live server with real HTTP:
  account, plan (12 sections), review register, ask with citations, the plan's own skills, a public
  skill path, an expiring share link, a sign-off, the digest, the export as a download, deletion, and
  the dead link afterwards. Thirteen steps; it fails at the first disagreement.
- **Every user story, its route and its test:** [`USER-STORIES.md`](USER-STORIES.md) — 26 stories,
- **The interface in French and Spanish, and where the boundary is:** [`I18N.md`](I18N.md) — keys are the English strings, content stays as authored, and how to add a language.
- **Releasing the Android app:** [`APK-RELEASE.md`](APK-RELEASE.md) — the keystore, the signed build, the CI secrets, and what is not automated.
- **Cloudflare, Vercel, or both:** [`CLOUDFLARE.md`](CLOUDFLARE.md) — why a Next.js caching playbook does not apply here, the byte arithmetic, and the one-line change that makes year-long caching honest.
- **Being found, and being shareable:** [`SEO.md`](SEO.md) — 423 generated pages, structured data, `llms.txt`, the `baseUrl` step, and how to verify it in Search Console.
- **Moving your work between devices:** [`SYNC.md`](SYNC.md) — the exported file is the sync story; what a real backend would need, written down.
- **Privacy:** [`PRIVACY.md`](PRIVACY.md) — nothing collected, nothing sent; the text to publish with a store listing.
  each with the flow that serves it and the check that would fail if it broke, plus the four
  deliberate limits.
- **What is deployable, and what is not:** [`DEPLOY.md`](DEPLOY.md) — the app is a static site
  (`app/www`, settings in `vercel.json`); `site/` is a one-page atlas that can be uploaded as three
  files when the repository cannot be linked; the product is a process with a disk, and Vercel is not it.
- **Nothing here is deployed for you.** `python3 -m planner serve` is the whole deployment: one
  process, one SQLite file, no build step. A hosted instance is an operational decision (backups, a
  domain, TLS, a payment account), not a missing feature.
