# Changelog

Dated, because the catalogue's value is that its claims carry a date. Versions follow
[semantic versioning](https://semver.org/) for the tooling; the catalogue itself is re-verified
rather than versioned.

## Unreleased — a launch you can answer for

The catalogue could be crawled; it could not yet be *launched*. There was no privacy page at a URL, no
way back into a forgotten account, no security headers on the product, no backup procedure that had
been restored, and the Android target was two API levels behind what Play accepts.

### Changed

- **One shell across the catalogue and the planner.** `identity.json` is now the single source for the
  name, tagline, repository links, navigation and footer; `tools/prerender.py` and the planner both
  read it. Both surfaces end in the same four-column footer, the planner's header gains a **Catalogue**
  link when `PLANNER_CATALOGUE_URL` is set, and the catalogue gains **AI Skills Planner** when
  `site.config.json` → `plannerUrl` is set. Neither URL is invented when unset.
- **One palette.** The planner now uses the catalogue's light theme values (`--ink`, `--paper`,
  `--card`, `--line`, `--accent`, dark mode against the catalogue's default theme), with a test that
  fails when a mapped value drifts. `docs/DESIGN.md` records the mapping and the deliberate
  typography difference.
- **One name.** The catalogue, the Android app, the PWA, the planner product and the docs now carry
  the brand **AI Skills** (the planner surface is **AI Skills Planner**). Machine identifiers stay put
  on purpose: the plugin id `skills-directory`, the CLI `skillrouter`, the package `com.cyberelias.skills`
  and the repository slug still install and upgrade as before.

### Added

- **AdSense support, off by default.** `tools/ads.py --enable ca-pub-… <slot>` configures a publisher
  and rewrites the CSP in `vercel.json` to allow exactly Google's ad origins; `--disable` restores the
  strict policy byte for byte. With a publisher set, the build emits `ads.txt`, a verification meta
  tag, one labelled unit on content pages only (`/repo/`, `/area/`, `/role/`, `/pack/`), and an
  opt-in consent gate: no script, request or cookie until the reader chooses "Allow ads", changeable
  from **Ad settings** in the footer. Off, the bundle contains no ad markup, no ad script, no
  `ads.txt` and no third-party origin in its policy. `docs/ADSENSE.md` has the review checklist and
  the placement policy; 18 tests hold both positions of the switch.
- **Session management**: `GET /api/account/sessions` lists every device with address, sign-in time,
  expiry and an opaque id (never a token); `DELETE /api/account/sessions/<id>` ends one and clears the
  cookie when it is the caller's; `POST /api/account/sessions/revoke-others` keeps the current device.
  The account page shows the list with "Sign out everywhere else", and seven tests cover the two
  rules: a session id cannot be replayed as a token, and only your own sessions can be ended.
- **Shared rate limits**: the sliding window moved from process memory to SQLite (`rate_limits`, schema
  v4), so two workers share one budget and a restart does not reset it. Six tests cover the cross-
  instance behaviour, the sliding window and pruning.
- **`tools/loadtest.py`**: a standard-library load test (statuses, mean/p50/p95/max, requests per
  second) whose exit code is a real gate — 5xx or a p95 over budget fails. Four tests pin the
  percentile maths and run it against the product in-process.
- **The app's own AI skill atlas** (`skills/atlas/`): 23 skills, each written for this repository —
  when to use it, what the app already does, a procedure, the gates that must pass, the anti-patterns
  that waste a review, and twelve verified source repositories with licence, state and verification
  date. Generated from `tools/atlas_source.py` by `tools/build_atlas.py`; nine tests in
  `app/tests/test_skill_atlas.py` prove every cited repository exists with the licence shown, every
  referenced path and gate exists, and the output is reproducible. `docs/AI-SKILLS.md` maps the skills
  to the 72 planning areas, the owners who must sign the non-code angles, and the honest cost of
  "free".
- **`tools/vendor_atlas_sources.py`**: copies the 248 distinct source repositories' READMEs into a
  git-ignored `.atlas-sources/` with a provenance header (licence and commit), skipping the 28 rows
  whose licence is unclear or absent. Reading material for a session, never redistribution.
- **`robots.txt` and `sitemap.xml` on the planner product**, with canonical, `robots`, Open Graph and
  `WebApplication` JSON-LD on the landing page; share pages keep `X-Robots-Tag: noindex`. Only `/` is
  a real URL for the hash-routed app, so only `/` is sitemapped.
- **Five generated trust pages** in `app/www` — `/privacy/`, `/terms/`, `/refunds/`, `/accessibility/`,
  `/licences/` — written as Markdown in `docs/legal/` and rendered by `tools/legal.py`, so the
  published page and the source cannot drift. They carry canonicals, breadcrumbs and the site
  navigation, and the footer now links them from every catalogue page.
- **`/.well-known/security.txt`**, generated when `site.config.json` has a `baseUrl` (a `Contact` needs
  a real domain).
- **Password reset and email verification** in the planner product: a hashed, single-use, 30-minute
  reset token; a seven-day verification token; a reset link that opens a plain HTML form with no
  JavaScript; a resend endpoint; and every other session ended when a password changes. 13 tests cover
  the path, including that `/api/auth/forgot` answers identically for an address with and without an
  account.
- **Security headers on every product response**: CSP with no inline script, `frame-ancestors 'none'`,
  `nosniff`, `Referrer-Policy`, `Permissions-Policy`, and HSTS when the proxy says HTTPS.
- **`deploy/`**: a systemd unit with a hardened sandbox, a Caddy config, a nightly backup script with
  `integrity_check` and an offsite copy, and a restore drill that boots the product against the copy.
- **`docs/OPERATIONS.md`**: the register of accounts and fingerprints, six runbooks, the monitoring
  matrix, the cadence, and the deadlines that bite.
- **`.github/dependabot.yml`** for pip, npm and Actions.
- **A `Dockerfile`**, for the hosts that will not take a build command: two stages, the bundle built
  by `tools/vercel_build.sh` in `python:3.13-slim` and served from `app/www` by `caddy:2-alpine` on
  `{$PORT:8080}`. It answers the deployment error this repository kept producing — *"Could not find a
  Dockerfile, nor detect a runtime or framework"* — caused by there being no root `package.json` to
  detect and no committed bundle to serve. Headers and cache policy are the ones `vercel.json`
  declares; `app/tests/test_container_config.py` (10 tests) fails when the copies drift or when
  `.dockerignore` drops something the build reads. `docs/DEPLOY.md` has the Fly/Render/Railway/Cloud
  Run settings.

### Changed

- **The Capacitor 9 bump is held back until the Android scaffold is migrated.** The dependabot
  bumps to `@capacitor/cli`/`@capacitor/android` 9.1.1 left `@capacitor/core` at `^6.2.0`, so `npm ci`
  died on a peer conflict in every job that touched npm; matching core to 9.1.1 then moved the
  failure to `npx cap sync android` ("The Capacitor CLI requires NodeJS >=24.0.0") and to the Gradle
  assemble, because the `app/android/` scaffold is still the 6.x one. All three packages are back at
  `^6.2.0` — the combination that builds — and the major upgrade wants its own PR with `npx cap
  migrate`, a look at the androidx versions in `variables.gradle` and a device check. CI moved to
  Node 24 anyway, so that PR only has to change the packages.
- **Android targets API 36.** `compileSdkVersion`/`targetSdkVersion` are 36, AGP is 8.9.2 and Gradle
  8.11.1, and CI installs the platform. Play has required API 36 for new apps and updates since
  2026-08-31; `targetSdk 34` could not be uploaded at all.
- **The catalogue re-verifies monthly**, not quarterly: the claim is dated, and 45 days is the window
  in which it is still true. `build_app.py` now warns when the date is older than that.
- **`vercel.json`** sends `no-cache` for the five legal pages too, and `app/www/_headers` follows.
- Test counts: app unittests 31 → 37, planner 237 → 257.

## Unreleased — a URL for every row

The app was one indexable page: it rendered from JSON in the browser, all of its views lived behind
`#/…`, and the served HTML held 48 words. Search engines and link previews had almost nothing to work
with. Both problems have the same cause — a route that is not a URL — and the same fix.

### Added

- **416 generated documents** in `app/www`, one per view: `/repo/<owner>/<name>/`, `/pack/<CODE>/`,
  `/role/<ID>/`, `/area/<ID>/`, `/packs/`, `/roles/`, `/plan/`, `/about/`, plus `noindex` pages for
  the personal views so a deep link never 404s. Each carries a unique title, a description, a
  canonical, Open Graph and Twitter tags, a heading, its links, and the row's facts as text —
  `tools/prerender.py`, run by `build_app.py`, so `--check` proves they match the catalogue.
- **Structured data**: `BreadcrumbList` on every page, `SoftwareSourceCode` on a row, `ItemList` on a
  pack and the home page, `WebSite` on the home page.
- **Real paths instead of fragments.** The router parses `location.pathname`, pushes paths, and
  intercepts internal links so a click is still instant — while middle-click, "open in new tab" and a
  crawler all get the document. Old `#/…` links are rewritten to their path on arrival.
- **`robots.txt` and, when `site.config.json` has a `baseUrl`, `sitemap.xml`** with a `lastmod` of the
  catalogue's verification date.
- **13 pre-render tests and 9 header tests**: missing pages, duplicate titles, over-long
  descriptions, wrong canonicals, indexable personal views, broken internal links, inline executable
  scripts, unrooted assets, and a sitemap claimed without existing.

### Changed

- `vercel.json` now sends `no-cache` for every directory page (twelve prefixes) as well as `/`,
  `/index.html` and `/sw.js`, and the generated `_headers` translates `(.*)` to `*` so Cloudflare
  Pages enforces the same thing.
- `app/tests/ui.test.mjs` grew to 121 checks (path routing, hash rewriting, click interception, tab
  links, pack and search paths); the browser suite to 42 (a row served with no JavaScript, a legacy
  hash link, `robots.txt`).

## Unreleased — caching that a CDN can believe

The bundle had no cache policy beyond a `no-cache` on the service worker: every repeat request
revalidated, and nothing could be cached for long because no URL ever changed. That is now fixed at
the source, and the same rules reach two hosts.

### Added

- **Content-stamped asset URLs.** One build id, computed from the shell and the catalogue, is written
  into `index.html`, into the module imports of `app.js` and `core.js`, and into the service worker's
  precache list. `Cache-Control: public, max-age=31536000, immutable` is now honest: a new build is a
  new URL.
- **`app/www/_headers`, generated from `vercel.json`** so Cloudflare Pages and Netlify enforce the same
  rules as Vercel, with the catch-all first and specific paths after it.
- **`app/tests/test_headers.py`** — 9 tests that fail if the two header sources drift, if a file cached
  for a year is not stamped, if `/`, `/index.html` or `/sw.js` stops revalidating, or if the service
  worker precaches a different URL from the one the HTML asks for.
- **A Cloudflare Pages deploy** (`.github/workflows/cloudflare-pages.yml`), inert until
  `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID` exist — the one change that takes the bytes off
  Vercel entirely.
- **`docs/CLOUDFLARE.md`** — which parts of the usual "Cloudflare in front of Vercel" playbook do not
  apply to a 337 KB static bundle with no Next.js, no sessions and no API, the arithmetic for the
  Hobby transfer limit, and the three-way host comparison.

### Changed

- The catalogue is served `max-age=3600, stale-while-revalidate=86400` instead of revalidating on
  every request; the service worker keeps it network-first, so a refresh still lands.

## Unreleased — a release you could actually ship

Three gaps were left in the production pass, each with a reason. Two are now closed and the third is
written down instead of pretended away.

### Added

- **Signed Android releases.** `app/android/app/build.gradle` reads a keystore from
  `app/android/keystore.properties` (gitignored) or from `SKILLS_KEYSTORE*` environment variables,
  warns loudly when neither is present, and never produces a release build that pretends to be
  signed. `sh tools/build_apk.sh release` builds and prints the APK and AAB paths;
  `docs/APK-RELEASE.md` has the keytool command, the four CI secrets, and the pre-upload checklist —
  including that losing the key means nobody can ever update the app.
- **A signed CI job.** `.github/workflows/android.yml` gains `signed`, gated on the secrets, which
  decodes the keystore, builds, and then runs `apksigner verify --print-certs` — a build that is not
  actually signed fails there rather than at the upload.
- **The store listing, prepared.** `store/listing/en-US/` holds title, short and full description and
  "what's new" within Play's limits, and `store/listing/README.md` lists the five screenshots to take
  and why each one: mock-ups would misrepresent the product, so they are the one part left to a
  device.
- **A privacy policy to publish.** `docs/PRIVACY.md` — nothing collected, nothing sent, what is in
  `localStorage`, what the refresh workflow calls, and how to delete it.

### Changed

- **Export/import now moves the whole profile**, not just the plan: plan statuses, saved rows, the
  compare list, the audit selection and the interface language. The file is named
  `skills-directory-profile-<date>.json`, and import is still all-or-nothing — a file with no plan is
  refused rather than half-applied. `docs/SYNC.md` states what that means and what a real backend
  would take.

## Unreleased — the interface in three languages

The app was English-only. Every label, button, status and message now has a French and a Spanish
translation, chosen under More → Language and remembered with the rest of the settings.

### Added

- **English, French, Spanish and "Automatic"** (which follows the browser). `<html lang>` follows the
  choice, so a screen reader pronounces the interface correctly.
- **A coverage test, not a promise.** `t()` records every key the interface asks for; the test suite
  walks all thirteen routes and fails with a list of any key either dictionary is missing — 144 keys
  today.
- **`docs/I18N.md`** states the boundary: interface text translates, catalogue content does not,
  because it is data with a source and a verified date, and dates stay ISO so they are never
  ambiguous.

## Unreleased — the account page worth showing

The product pages (`planner/product/web/`) carried the plan a reviewer sees after a scan; the
styling had not kept up with the rest of the repository's screens. This is presentation only — no
selector the tests assert on was renamed and no behaviour changed.

### Changed

- **Tokens, not one-offs.** `--shadow-sm/md/lg`, `--ease`, `--ease-out`, `--radius-lg` and `--rail`
  join the palette, so elevation and motion are decisions, not per-rule numbers.
- **A surface with depth.** A radial wash behind the page, `optimizeLegibility`, an accent
  `::selection`, animated `:focus-visible` rings, and hover/focus transitions on buttons and fields.
- **A header that stays.** `.top` is sticky with blur and saturation, the section nav (`.snav`)
  sticks under it with a mask fade, and table headers stick while the numbers scroll.
- **Cards that respond.** `.card` lifts on hover; `.price-card.feature` gets an accent ring and `✓`
  bullets; bars are gradients; figures use tabular numerals so columns line up.
- **Motion that means something.** Modals fade in, sheets rise, toasts slide — each 120–240 ms and
  all of it cancelled under `prefers-reduced-motion`.
- **Two more media.** A full dark palette under `prefers-color-scheme: dark`, and a print sheet that
  drops the chrome and keeps rows from breaking across pages. `index.html` declares
  `color-scheme: light dark` and both `theme-color` values so mobile browsers tint the bar correctly.

## Unreleased — production paths, not just features

The app worked; it did not yet behave like something you would ship. This closes the gaps a release
checklist asks about, one story at a time — mapped in `docs/USER-STORIES.md`, 26 stories with the
route, the code and the test behind each.

### Added

- **A page per repository.** A row used to leave the app the moment you tapped it. `#/repo/<slug>` now
  carries the facts first: licence and what class it is, archived/dormant/active, the quality signal,
  the verified date and its age, the planning areas it can serve, and only then the way out to GitHub.
- **Shareable searches.** The query and filters live in the URL (`#/search?q=…&licence=permissive`), so
  a search can be sent, bookmarked or reloaded. ⧉ Copy link puts the current view on the clipboard,
  with a fallback for browsers that refuse the clipboard API.
- **Report this row.** A row page opens a pre-filled issue carrying the slug and the catalogue date, so
  a wrong licence or a moved repository can be fixed by whoever notices it.
- **Freshness on screen.** The hero, the row page and About all state how old the answer is, and past
  45 days About says so as a warning rather than a date.
- **An update path.** When a new shell is waiting, a bar offers Reload; the button posts
  `SKIP_WAITING` and reloads. `sw.js` gained the message handler behind it.
- **A build stamp on screen.** `data/version.txt` is read at boot and shown under More, next to the
  data date and whether this browser is actually saving anything.
- **A retry button** when the catalogue fails to load, instead of a sentence telling you to try later.

### Changed

- **Storage is schema 2** (`sd.v2`). A `sd.v1` store is migrated on read — favourites, plan statuses,
  compare and audit selection survive; values it does not understand (a plan status that is not
  `done`/`skip`) are dropped rather than carried forward. Writes record `schema` and a `saved` stamp,
  and a refused write (private mode, quota) is surfaced in More instead of swallowed.
- **URLs with slashes work**: `parseHash` keeps the rest of the path, so `#/repo/owner/name` addresses
  a row whether or not the slug is percent-encoded.
- **A content security policy** ships twice: as a `<meta>` for any static host and as a header for
  Vercel (`default-src 'self'`; inline styles only; no frames), alongside `Permissions-Policy` and
  `X-Frame-Options`. Row URLs are scheme-checked before they become links.
- **Focus follows the route**: a route change moves focus to the new heading for keyboard and screen
  reader users, but never steals it from a field someone is typing in.

### Tests

`app/tests/ui.test.mjs` 68 → **86 checks**: the row page and its facts, the pre-filled report link,
pasted search links restoring words and filters, the address bar following what you type, copy-link,
focus on route change, freshness, the CSP, the update bar, and the storage migration. The suite's
navigation helper now uses `replaceState` + a `hashchange` event because jsdom's asynchronous fragment
navigation could re-apply a URL after the app had rewritten it.

## Unreleased — the app looks like the work it does

A redesign, not a repaint: the app now has a design system instead of a stylesheet.

### The second pass: the app gets art, not decoration

The first pass made the app coherent. This one gives it an identity, generated from its own data so
the offline bundle gains no images and makes no requests.

- **A tile per repository.** Initials, a gradient from a six-colour palette chosen by hashing the
  slug, and a light angle from the same hash — 267 rows that read as one system, deterministic per
  row.
- **A coat of arms per pack.** Three arcs cut at seeded angles over a shared gradient, unique ids and
  all, carried into the pack view's header where its twenty rows start.
- **A hero instead of a header.** Three drifting orbs in amber, teal and violet under SVG grain, an
  eyebrow with a live pulse, display type to 3.5rem with the operative word in gradient text, a
  raised search field, and four stats that state the catalogue's size.
- **A start-here card**: the highest-Q row among active, permissive repositories, labelled with the
  rule that picked it. The data chooses; the page says so.
- **Ranked rows are numbered**, status buttons say `○ Open / ✓ Done / ⊘ Skipped`, and the six plan
  layers each carry a coloured thread on their left edge.

- **Roles and coverage got drawn too**: every role family carries its own mark, and an audit draws
  coverage as thirteen segments you can read before you read the sentence.

`app/tests/ui.test.mjs` grew from 45 to 67 checks: the hero and its stats, one spotlight and that it
matches the data's own pick, a tile per row and its palette, a sigil per pack with unique gradient
ids, drawn from geometry rather than an image, the rank pills, the plan's six layers, the family
marks, and the coverage strip with its label.

### Changed

- **`app/styles.css` is a token sheet.** Colour, radius, depth, rhythm, motion and type live in
  custom properties with a complete light-theme override; components read them, so the two themes
  cannot drift apart. Dark is deeper and quieter, the amber accent is spent sparingly, and every
  surface carries a hairline border instead of a hard edge.
- **The theme button cycles system → light → dark.** It starts on *system* and follows the OS while
  that is the choice; the glyph, the `aria-label`, `data-theme` and `<meta name="theme-color">` all
  follow the resolved theme. The old two-way toggle ignored the OS entirely.
- **The layout becomes a rail on wide screens.** Past 960px the bottom tab bar moves to a left rail
  and the content re-centres; the pack grid goes to three columns; the toast follows the content, not
  the viewport.
- **Motion is real but escapable.** Cards and packs stagger in, the plan's progress ring animates
  its own `--p` through a registered `@property`, route changes cross-fade with
  `document.startViewTransition` where it exists, and `prefers-reduced-motion` removes all of it.
- **Keyboard and screen reader work.** `/` and `Ctrl/⌘K` reach search from any view, `Escape`
  clears it, the box shows a `/` key cap and advertises `aria-keyshortcuts`; the view heading is
  announced through one `role="status"` region instead of turning the whole view into a live region.
- **Search, filter and status controls got the states they were missing** — hover, active, pressed
  and focus-visible on every control, a glow on the focused search box, and dashed dividers where the
  list needed air.
- **The app prints.** `@media print` removes the chrome and keeps cards unbroken.
- Service-worker cache bumped to `sd-shell-v2` so an installed app picks the redesign up without a
  reinstall.

### Added

- `app/tests/ui.test.mjs` gained 18 checks over the interface itself: the three-way theme cycle, the
  resolved theme and the browser-chrome colour, the page title per route, the live region, the
  keyboard shortcut and its hint, and that the shell loads no script it does not ship.

## Unreleased — the planner becomes a product

The engine was a thing you ran. This is a thing you sign into.

### Added

- **The plan leaves as work** — `planner export --issues json|csv|md` writes one issue per area in
  scope, each carrying the framework's requirement, the evidence that closes it, the gate it blocks
  and the role accountable; `--unknowns` adds the unanswered questions as their own tickets. Import
  straight into Linear, Jira or GitHub Issues. The Export tab in the app downloads the same files, and
  the catalogue answers "what do we build it with" per role, with licences, maintenance state and the
  date each row was verified — labelled as a listing, not an endorsement.
- **A gate that fails a build** — `planner gate plan.json --register register.json --require G0,G1`
  prints the review, names the first blocked item and its reason, and exits non-zero. The reusable
  workflow `.github/workflows/plan-gate.yml` runs it in CI and keeps the review as an artefact and in
  the job summary, so a signed-off gate is a fact in the pipeline.
- **Ask the plan, and be told when it does not know** — `POST /api/versions/<id>/ask` retrieves the
  plan's own passages (areas, evidence, risks, roles, gates, sections) and answers with quotations and
  their sources. No model in the path, so an answer can always be checked; no match means "the plan
  does not say", not a guess. Ten curated templates with the answers and the scope each produces give
  the composer a starting point without a gallery of other people's plans.
- **Teams: invite by email, comment on the plan, read the audit trail** — `POST
  /api/projects/<id>/members` invites an address; whoever registers with it sees the project with
  their role, reads every version and comments on it (optionally against an area id). Teammates cannot
  generate, clarify, rewrite, invite or delete: those stay with the owner, and each attempt is a 403 in
  a test. `GET /api/activity` lists what happened, and a teammate's comment reaches the owner's trail.
- **A compliance starter pack that counts its own gaps** — DPIA, data map, WCAG 2.2 AA and ASVS
  documents generated from the plan's in-scope areas and the version's data entities, each with the
  role who must sign it, each TODO counted and named. Labelled, on every page, as a starting document
  and not legal advice. `planner compliance --dir docs/compliance`, or
  `GET /api/versions/<id>/compliance`; the Export tab downloads each document.
- **The living plan: a digest that can only say what the register supports** — `planner digest` and
  the Overview card report gates open, absent and overdue items, evidence older than 180 days, what
  moved since the previous version and who has signed it. An unsaved register is stated, not assumed.
  Reviews now persist their register with the version, so the digest and the next reader see the same
  evidence.
- **Read-only review links with client sign-off** — `POST /api/versions/<id>/share` returns
  `/s/<token>`, a server-rendered page that opens without an account, cannot be edited, and works
  printed. Readers record a decision (approve / changes, name, role, note) against that exact
  version; the owner sees opens and sign-offs in the Export tab, the audit trail, and can close the
  link. `noindex`, `no-store`, rate-limited per address, and tokens are 24-char random strings.
- **What-if planning, free** — `POST /api/versions/<id>/variants` plans the same idea under other
  answers and diffs it: areas entering or leaving scope, what is deferred, questions closed, tiers
  that moved. Deterministic, so the comparison cannot be kinder than the plan, and no credit is spent.
  The clarify panel has the button ("See what changes") next to the paid re-plan.

- **The app** (`planner/product/`) — one process, one SQLite file: accounts, projects, saved
  versions, a job queue and Stripe. `python3 -m planner serve` serves it on `:8090`, `/play` keeps the
  old open playground, and `--playground` serves only that.
- **AI composition** (`planner/ai.py`, `planner/compose.py`) — any OpenAI-compatible endpoint writes
  twelve sections (use cases, scenarios, flows, business model, logic, data, UX, system, risks,
  delivery, metrics, summary) *inside* the deterministic plan, under a grounding prompt that forbids
  market sizes, competitor names, prices, invented dates and legal conclusions. Framework drafts stay
  available with no key at all, are labelled as such, and say why; a failed call spends no credit.
- **Keyless model chains** — a local gateway (FreeLLMAPI, LiteLLM, Ollama, vLLM) needs no key at all:
  `PLANNER_AI_BASE_URL` plus a comma-separated `PLANNER_AI_MODEL`, or `auto` to take the endpoint's
  own list. Each model is tried in turn; the one that answers is promoted for the rest of the process;
  a broken one costs a request, not the plan. A single weak model now starts with one pass and falls
  back to the twelve-call path on failure, so naming one free model never means "no plan".
- **Section-by-section composition** — on a chain, the twelve sections are twelve calls, because a
  free model can write one section and cannot emit a 7 000-token object. Failures are per section: the
  framework's wording stays, the tab is marked, and the header counts what the model wrote
  (`meta.source` is now `model`, `mixed` or `framework`; `meta.sections` carries the provenance of
  each one).
- **`planner ai`** — what this machine would use, the models the endpoint offers, and `--probe` to see
  which actually answer, with timings and the verdict. Exits 1 when nothing answers.
- **The idea starts on the landing page** — type the app, hit "Plan this app", and it survives the
  sign-up wall into the composer. Nobody types their idea twice.
- **The plan asks you questions** — `POST /api/versions/{id}/clarify` returns two or three questions
  the plan cannot answer, cached per version. A model writes them against this plan; without one you
  get the plan's own unresolved questions *with the engine's own options*, so an answer changes scope
  rather than decorating it. Answering writes a new version, which can be diffed against the old one.
- **Rewrite one section** — `POST /api/versions/{id}/sections/{key}` writes that section again into a
  new version (never overwriting the old one), for one credit, with the run recorded in the version's
  metadata. Refused honestly (`409`) when no model is configured.
- **Progress that names the work** — the job's stage detail carries "section 7 of 12 · risks" as the
  composer writes, and the bar is determinate from it. One pass, twelve passes, and the fallback from
  the first to the second are all visible in the job and in `meta.warnings`.
- **`compose_plan` MCP tool** — the same twelve sections over MCP, from the server's own
  `PLANNER_AI_*`, falling back to a labelled framework draft.
- **Accounts and entitlements** — pbkdf2 passwords, hashed session tokens in `HttpOnly; SameSite=Lax`
  cookies, 3 free AI generations per account, unlimited framework drafts, per-IP rate limits.
- **Web-only payments** — Stripe Checkout plus a signature-verified webhook; credits are granted by
  the webhook and by nothing else. Billing routes answer `403` to the installed app, so the phone
  build cannot take a payment, and no billing SDK is shipped in it.
- **A real page** — no build step: landing, sign-in, projects, composer with 12 optional questions, a
  progress-polled generation, fifteen tabs per version (twelve sections plus framework map, gates and
  export), review-register download, diff download, pricing, upgrade.
- **Tests** — 27 HTTP-level product tests (`planner/tests/test_product.py`) covering auth,
  access control, the job queue, versions, review, a fake model including malformed output, credits
  and signed/unsigned webhooks; 17 for model access (`planner/tests/test_ai.py`) against a real
  OpenAI-shaped server that fails, lies and comes back empty; and 33 jsdom checks
  (`app/tests/planner-product-ui.test.mjs`) that render every tab from real engine payloads.

### Changed

- `planner serve` now starts the product; the old surface is `planner serve --playground`.
- `/api/projects/{id}/diff?a=&b=` is its own route instead of an action on the project.
- Invalid answers to `/api/projects` and `/api/plan` are refused with the valid options listed,
  rather than silently dropped.

## Unreleased — the plan becomes a living artefact

A generated plan is a document; a reviewed plan is a decision record. This release adds the loop.

### Added

- **`planner review`** (`planner/review.py`) — reviews a saved plan against an evidence register using
  the rubric in `GATES.md`: every item is E / D / O / X, a gate opens when nothing is X and no O item
  is critical. Enforces linkable evidence (an artefact with no date is X), dated unknowns, no
  self-signing after G2, expiring waivers (an expired one *fails* the gate), and stale evidence
  (older than 180 days) as a dated condition. `--template` writes the empty register to fill in;
  `--today` makes a review reproducible.
- **`planner diff`** (`planner/diff.py`) — exactly what changed between two saved plans: tiers with
  their reasons, areas in and out of scope, questions resolved or opened, ownership shifts, gate
  evidence added or removed. Two identical plans say "nothing changed", which is the point of a
  deterministic planner.
- **MCP tools** `review_plan` and `diff_plans` — an agent can hold a plan to its own evidence.
- **21 tests** — 14 for the review rubric, 7 for the diff; and the CI planner job now runs the whole
  loop headless (plan → register → review → diff).

## 1.2.0 — 2026-12-10

The knowledge base becomes a tool: describe an app, get the plan it implies.

### Added

- **`planner/`** — `engine.py` (archetype, profile, applicability, gates, roles, coverage, risks,
  unknowns, ordered actions), `extract.py` (parses `MASTER.md`, `GATES.md`, the atlas and the
  ownership matrix, and fails if a document changes shape), `render.py` (Markdown plan and a
  one-screen summary), `cli.py` (`plan`, `questions`, `classify`, `explain`, `serve`).
- **`planner/spec/questions.json`** — 23 questions: 22 from Part B of `ASSESSMENT.md`, plus `scale`,
  which exists because the atlas tiers are aspirational.
- **`planner/spec/rules.json`** — 24 trigger rules with the document and section each comes from, a
  60-area universal spine, tier floors for C/A/P, light-by-complexity and depth tables, and one way
  to close each unanswered question.
- **Browser UI** (`planner/web/`) — no build step: the page posts `{idea, answers}` to `/api/plan` and
  renders what the Python engine returns. Assumptions are shown with the word that triggered them;
  areas filter by state and text; Markdown and JSON download.
- **`plan_app` MCP tool** — same engine over the MCP server, with `summary`, `markdown` and `json`
  formats, so an agent plans instead of guessing at scope.
- **59 tests** — spec integrity (every rule, synonym, gate and light-area points at something real),
  plan invariants (exactly one state per area, reasons for every required area, gates never mention
  out-of-scope areas, deterministic output), inference grounding, rendering, CLI validation errors,
  the HTTP API and the MCP tool.
- **`app/tests/planner-ui.test.mjs`** — twenty jsdom checks that drive the real page against a real
  engine payload: questions load, a submission plans, every state renders, the filter filters,
  changing an answer re-plans, and a one-word idea never reaches the API.
- **CI** — a `planner` job: documents parse, the suite passes, and a plan writes without a display.
  The app job now runs the planner UI checks too.

### Changed

- Classification now weights shape over incidental domain words: “marketplace … restaurants” is a
  two-sided marketplace, not a restaurant POS. 221 synonyms, each pointing at a real archetype and
  tested against the atlas.
- Tier ratings come from what the answers oblige; the atlas rating is shown as a prior, and a
  two-step disagreement is named in the plan instead of applied silently.
- Conditional and deferred are now distinct states with distinct sentences; an area with a live
  trigger is conditional, everything else deferred is listed with what would bring it back.
- The Android app's version advances to 1.2.0 (`versionCode 2`) so the release tag and the binary
  it ships agree.

## 1.1.0 — 2026-12-10

The catalogue becomes an app. Same data, same ranking, no network.

### Added

- **Android app and PWA** (`app/`) — six screens over the same CSV: search with the identical
  ranking, 14 packs, 53 roles with adjacent packs, the 72-area plan with per-area status and the
  nine master fields, the capability audit, and a four-way comparison. Saved rows, plan progress
  and theme persist on the device; the plan exports and imports as JSON.
- **Capacitor 6 Android project** (`app/android/`) — minSdk 22, compileSdk 34, branded launcher
  icons, round icon, adaptive foreground and splash, all generated by `tools/build_app.py`.
- **`.github/workflows/android.yml`** — builds a debug APK, asserts the APK actually contains
  `index.html` and `catalogue.json`, uploads it as an artifact, and attaches it to the GitHub
  release when a `v*` tag is pushed (3.5 MB, `skills-directory-v1.1.0.apk`).
- **`app/core.js`** — a port of `router/search.py` and `router/audit.py` whose vocabulary
  (`app/lang.js`) is generated from the Python source, so the two cannot drift.
- **Tests** — 8 Python bundle checks against the CSVs, 14 ranking-parity cases between JS and
  Python, and 26 jsdom checks that drive the real UI.

### Changed

- `tools/build_app.py` generates the bundle, vocabulary, icons, `www/` and every native resource;
  `--check` runs in CI so a stale bundle cannot ship.
- `validate.yml` gains an app job: bundle freshness, bundle tests, parity and UI.

### Known limits

- The APK is built and inspected in CI, but has not been run on a physical device from this
  repository.
- The CSS has no screenshot regression test; the UI tests assert structure and behaviour only.
- Release signing is not automated. A Play Store build needs a keystore and a `release` variant.

## 1.0.0 — 2026-12-10

First public release. The catalogue rows were verified against the GitHub API on this date; every
skill, report and CLI answer states it.

### Added

- **`skillrouter`** — CLI (`ask`, `role`, `pack`, `packs`, `roles`, `audit`, `report`, `doctor`) and
  an MCP server (`search_repositories`, `role_pack`, `capability_audit`, `catalogue_status`) over the
  catalogue. Standard library only; no network calls.
- **Capability coverage audit** — a scope of areas or roles mapped onto 13 capability domains, with
  the uncovered domains named and the roles that would own them.
- **Dated ecosystem report** — `skillrouter report --write` writes `directory/reports/<date>.md` and a
  snapshot; later runs show drift (added, removed, newly archived, re-licensed, star movement).
- **Installable plugin** — 13 generated skills, each ending in a dated twenty-repository pack, plus
  `/skills-directory:ask`; `.claude-plugin/marketplace.json` for `/plugin marketplace add`.
- **`pip install .`** — packages the catalogue data so the router works offline from anywhere.
- **Licensing** — MIT for code (`LICENSE`), CC BY 4.0 for documents, skills and catalogue data
  (`LICENSE-docs`); third-party terms unchanged in `THIRD-PARTY-NOTICES.md`.
- **30 router tests**, plus CI checks that packaged data, plugin skills and manifests are current.
- **A scheduled verification loop** — `.github/workflows/refresh.yml` re-reads the GitHub API
  quarterly, regenerates every artefact, and opens a pull request with the drift for a human to
  accept or reject.

### Changed

- `directory/build.py` now derives the route count for `directory/README.md` from `ROUTES` (was a
  hardcoded 35 against 38 actual routes).
- `directory/README.md` points at the router; `app-planning/INSTRUMENTS.md` documents the audit as an
  instrument; `SECURITY.md` covers `router/` and `plugin/`.

### Known limits, unchanged by this release

- 240 of 267 repositories have had no code scan. Nothing in the directory was executed.
- Python dependency advisories could not be checked offline; the zero-vulnerability result covers
  1,295 npm production dependencies across six lockfiles only.
- Licence data is what the GitHub API reports: 37 rows `NOASSERTION`, 9 with no licence detected.
- The router knows 267 repositories. New libraries are invisible until the catalogue is re-verified.
