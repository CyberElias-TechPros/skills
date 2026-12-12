# What people come to the app to do, and what happens when they do it

Every story below names the route that serves it, the code behind it, and the test that would fail if
it stopped working. A story with no route is either a deliberate limit or an open gap, and it says
which.

The app is a static bundle: no account, no server, no network at runtime. "Local" below means
`localStorage` under the key `sd.v2`, versioned so a future change can migrate instead of resetting.

| # | Story | Flow | Code | Test |
|---|---|---|---|---|
| 1 | **Find a repository for a job** | open → type words → ranked rows with the reason each one matched | `searchView`, `core.search` | `typing produces results`, `results explain why`, `first result is a load-testing tool` |
| 2 | **Narrow the answer** | chip filters for licence, agent skills, activity | `actions.filter` | `a pasted search link restores the filter` |
| 3 | **Someone sends me a search** | paste `#/search?q=…&licence=permissive` → the words and filters are restored | `parseHash`, `applyRoute` | `a pasted search link restores the words` |
| 4 | **Send what I am looking at** | ⧉ Copy link → toast | `actions['copy-link']` | `copy link puts the current view on the clipboard` |
| 5 | **Judge one row before leaving the app** | tap a row → licence, state, quality, verified date, what it can serve, open on GitHub | `repoView` | `a row has its own page`, `the detail page states licence, state and quality` |
| 6 | **A row is wrong** | row page → Report this row → a pre-filled issue with the slug and catalogue date | `repoView` | `a row can be reported, pre-filled with its slug` |
| 7 | **Know how current the answer is** | the hero eyebrow, the row page and About all carry the age of the data; past 45 days it warns | `freshness`, `daysSince` | `the search says how fresh the catalogue is` |
| 8 | **Keep a shortlist** | ☆ on any row → Saved | `actions.save` | `star saves to localStorage`, `saved view lists it` |
| 9 | **Choose between options** | ⇄ up to four rows → side-by-side facts | `compareView`, `actions.compare` | `compare shows the pick` |
| 10 | **Start from a capability, not a word** | Packs → a pack → its twenty rows, ranked | `packsView`, `packView` | `all packs listed`, `pack view shows 20 rows` |
| 11 | **Start from a role** | Roles → a role → primary + adjacent packs | `rolesView`, `roleView` | `roles listed`, `role view has 20 primary rows` |
| 12 | **Work the 72-area plan** | Plan → area → status cycles open → done → skipped; progress ring and per-layer counts update | `planView`, `areaView`, `actions.status`, `planProgress` | `plan lists 72 areas`, `status is stored`, `ring reflects progress` |
| 13 | **Take the plan somewhere else** | Export plan → JSON; Import plan → merges plan + favourites | `actions.export`, import handler | `export: 1 project(s)` (e2e), import covered by `migration keeps what it understands` |
| 14 | **Start over safely** | Reset plan asks first, then clears only statuses | `actions['reset-plan']` | `plan reset` path in the UI suite |
| 15 | **Find out what nobody owns** | Audit → pick roles and areas → coverage table and thirteen segments | `auditView`, `core.audit` | `audit reports coverage`, `coverage is drawn as thirteen segments` |
| 16 | **Know the limits before trusting it** | About: what it does not know, licences, GDPR/NDPA caveat, links | `aboutView` | `about states the licences`, `about disclaims legal advice` |
| 17 | **Install it as an app** | More → Install app (prompt), or the browser's own menu | `actions.install`, `manifest.webmanifest` | manifest parsed by `app/tests/test_bundle.py` |
| 18 | **Use it offline** | the service worker caches the shell and the data on install | `sw.js` | `test_bundle.py` covers the bundle; the SW is exercised on device |
| 19 | **Get a fix without reinstalling** | a new shell → "A new version is ready" bar → Reload posts `SKIP_WAITING` and reloads | `registerWorker`, `showUpdateBar`, `sw.js` message handler | `the update bar waits for an update` |
| 20 | **Use it with a keyboard** | `/` or ⌘/Ctrl-K reaches search, `Esc` clears, Tab order follows the page, focus lands on the new heading | `focusSearch`, keydown handler, hashchange | `slash jumps to search from anywhere`, `a route change hands focus to the new heading` |
| 21 | **Use it with a screen reader** | one `role="status"` region announces each heading; labels on every control; `aria-pressed`, `aria-current` | `announce`, `render` | `the live region carries the heading`, `the view is not a chatty live region` |
| 22 | **Use it in daylight or at night** | system → light → dark, following the OS on the first | `applyTheme` | `theme starts on the system choice`, `a click moves to light` |
| 23 | **Not lose my work when the app updates** | storage is schema 2; `sd.v1` is migrated on read, unknown values dropped | `readStored`, `loadStored` | `an old store is migrated, not lost`, `migration keeps what it understands` |
| 24 | **Know whether my work is being saved** | More → Storage says "not being saved" when the browser refuses (private mode, quota) | `saveStored`, `moreView` | `what is saved is versioned, not anonymous` |
| 25 | **Survive a broken bundle** | boot failure → the message plus a Try again button | boot catch, `actions.retry` | not in the suite — the failure path needs a network-less boot |
| 26 | **Print the plan** | `@media print` drops the chrome, keeps cards unbroken | `styles.css` | visual, not asserted |
| 27 | **Find a row from a search engine, or send one** | `/repo/<owner>/<name>/` is a real document with the facts, a canonical, Open Graph tags and `SoftwareSourceCode`; the app takes over when its script runs | `tools/prerender.py`, `parsePath` in `app.js` | `test_prerender.py` (13), `a row is a real page before any JavaScript runs` |
| 28 | **Follow an old link** | `#/roles` is rewritten to `/roles/` before anything renders | `parseRoute` | `an old hash link is rewritten to its path`, `an old hash link lands on the path it means` |

## Deliberate limits, and the story they close

- **No account, no sync.** Story 8 and 12 are local by design; export/import (13) is the sync story,
  and since this page was written it carries the whole profile — plan, saved rows, compare list,
  audit selection and language. `docs/SYNC.md` states the boundary and, in five steps, what a real
  backend with per-area merging would take. A server would need a backend, a policy and a
  data-protection note — the product in `planner/` is where that lives, not the catalogue app.
- **No machine-translated content.** The interface ships in English, French and Spanish (20 checks in
  `ui.test.mjs` prove coverage); repository descriptions stay as authored. `docs/I18N.md` says why and
  how to add a language.
- **No telemetry.** Nothing is sent anywhere, which is why 25 is the one failure path the suite cannot
  assert: there is no crash reporter to assert against. The button exists; a human has to press it.
- **No fuzzy typo tolerance beyond aliases.** Ranking is deterministic and explainable; a miss is
  reported as a miss (see `nonsense says so instead of guessing`) rather than padded with a guess.
- **Search covers 267 rows, not the internet.** The pack-level fallback says when nothing in the
  catalogue names your words.

## Order of operations, if you are changing this

1. `core.js` — pure functions, no DOM. Tests in `parity.test.mjs` keep it equal to `router/search.py`.
2. `app.js` — one `render()`, views returning strings, `actions` for mutations, storage through
   `loadStored`/`saveStored` only.
3. `styles.css` — tokens first, components second; no hex outside `:root`.
4. `tools/build_app.py` — regenerate `app/www`, then `app/tests/ui.test.mjs` for the flow that changed.
5. `docs/` and `CHANGELOG.md` — a semantic change without a note is an unfinished change.
