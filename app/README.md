# Skills Directory — the Android app

The catalogue, the roles, the audit and the 72-area plan, on a phone, with no network.
One codebase: a PWA you can install from the browser, and a Capacitor 6 shell that builds a
real APK.

| | |
|---|---|
| Package | `com.cyberelias.skills` |
| Android | minSdk 22, target/compile 34, AGP 8.2.1, Gradle 8.2.1 |
| Size | 3.5 MB debug APK (data bundle 189 KB, no network calls at runtime) |
| Dependencies | none at runtime — vanilla ES modules; jsdom only for tests |

## Install it

**As an app (no build required).** The folder is a complete PWA. Serve it over HTTPS and use
*Add to Home screen* / *Install app*:

```console
python3 -m http.server 8080 --directory app     # http://localhost:8080
```

Chrome installs it as a WebAPK: own icon, standalone window, offline via the service worker.

**As an APK.** Download `skills-directory-<version>.apk` from the
[latest release](../../releases/latest), or take the `skills-directory-debug-apk` artifact from any
`android` workflow run. To build locally you need JDK 17 + Android SDK 34:

```console
cd app
npm ci
cd .. && python3 tools/build_app.py && cd app
npx cap sync android
npm run android:build            # → app/android/app/build/outputs/apk/debug/app-debug.apk
```

Release signing is deliberately not automated here — add a keystore via GitHub secrets and a
`release` build type if you want a Play Store upload. Debug builds are signed with the standard
debug key, which is why Android warns about unknown sources when you install one.

**Releasing.** `sh tools/build_apk.sh release` produces a signed APK and AAB when a keystore is
configured — [`docs/APK-RELEASE.md`](../docs/APK-RELEASE.md) has the keytool command, the CI secrets
and the pre-upload checklist; `store/listing/` has the texts. Pushing a tag that starts with `v` builds the APK and uploads it to the matching
GitHub release, creating the release first if the tag arrives before it. If the tag was made in
the web UI and no workflow ran, dispatch it directly:

```console
gh workflow run android.yml -f tag=v1.1.0
```

## What it does

| Screen | What it is for |
|---|---|
| **Search** | The same ranking as `skillrouter ask`, including the explain-why line. Filters: permissive-only, agent skills, active-only. An empty result says the catalogue has no answer instead of inventing one. |
| **Packs** | 14 capability packs, twenty rows each, with the permissive share and the roles that draw on each. |
| **Roles** | 53 roles by family, each with its primary twenty and the adjacent pack at the boundary it shares. |
| **Plan** | The 72 areas of the App Planning Master System in six layers. Each area opens to its nine fields (purpose, requirement, options, depends on, risks, evidence, acceptance, lifecycle) plus the accountable role. Mark *done* or *skipped*; the ring shows decided/total. Progress stays on the device and exports as JSON. |
| **Audit** | Pick the roles you have and any areas you scoped; get which of the thirteen capability domains they engage, an opener repository for each, and the domains left with nobody accountable. |
| **Compare / Saved** | Up to four repositories side by side on licence, state, quality and date; and a saved list. |
| **About** | Data date, counts, licences, and what the app does not know. |

Plus: dark and light themes, deep links for every view (`#/pack/SEC`, `#/role/C9`, `#/area/S1`), so
Android's back button walks history properly; `navigator.share`-free by design — links open in the
browser so the app never asks for network permissions it does not need.

## The interface

One stylesheet (`styles.css`), no framework, no web font, no icon package: the app has to look the
same in a tunnel as it does on fibre, and every glyph is inline SVG.

- **Tokens, not guesses.** Colour, radius, depth, rhythm, motion and type are custom properties on
  `:root`, with a full light-theme override. Components read tokens; nothing hard-codes a hex.
- **Three-way theme.** The button cycles *system → light → dark*, starts on *system*, and follows the
  OS while that is the choice (`prefers-color-scheme` listener). The glyph, the `aria-label`, the
  `data-theme` attribute and `<meta name="theme-color">` all follow — the button names the choice,
  the page shows the result.
- **A layout that knows what it is on.** Mobile-first: sticky glass header, bottom tab bar with safe
  area insets. At 960px and up the tab bar becomes a left rail, the body shifts to meet it, the pack
  grid goes to three columns, and the toast centres in what is left.
- **Motion with an exit.** Cards and packs stagger in, the progress ring animates its own `--p`,
  routes cross-fade with `document.startViewTransition` where the browser has it — and all of it
  collapses to nothing under `prefers-reduced-motion: reduce`.
- **Keyboard.** `/` or `Ctrl/⌘K` jumps to search from any view and puts the cursor in the box;
  `Escape` clears it. The box advertises the shortcut with `aria-keyshortcuts` and shows it as a key
  cap until you start typing.
- **Read, not just seen.** One `role="status"` region announces the heading of each view instead of
  making the whole view a live region; focus rings use the amber token at 2px with an offset; the
  skip link lands on a focusable `<main>`; colour is never the only signal (state badges carry text,
  licences carry their own class and title).
- **It prints.** `@media print` drops the chrome, flattens the shadows and keeps cards unbroken,
  so a plan can leave the screen.

### The art is generated from the data

There is no logo pack, no stock illustration, no icon font, and no image file in the bundle — so
there is nothing to 404 and nothing to load. The identity is computed:

- **A tile per repository.** Two letters from its name, a gradient picked from a six-colour palette by
  hashing its slug, a light angle from the same hash. The 267 rows look like a system, not like
  confetti, and the same row always looks the same.
- **A coat of arms per pack.** Three concentric arcs, cut at angles and dash lengths derived from the
  pack code, over one shared gradient. Thirteen sigils that are each that pack's own, and the pack
  view carries it into the header where the list starts.
- **One aurora behind the search.** Three blurred orbs in amber, teal and violet, drifting on long
  alternating timers, under an SVG grain at 5% that keeps the gradients from banding. The search
  field sits on top of it as the one lit object on the page.
- **Display type that is allowed to be large.** A fluid clamp up to 3.5rem at −0.045em, with the
  operative word carried in an amber-to-teal gradient — the only gradient text in the app.
- **A start-here card the catalogue picks for itself**: the highest quality signal among rows that are
  active and permissively licensed, labelled with the rule that chose it rather than with taste.
- **Six threads for six layers** of the plan, each a colour on the left edge of its card, a mark per
  role family, and coverage drawn as thirteen segments before a sentence explains it.

### The flows, not just the screens

- **A page per row** (`#/repo/<slug>`): licence and its class, state, quality, verified date and age,
  the areas it can serve, GitHub, save, compare, copy link, and a pre-filled issue if the row is wrong.
- **Shareable searches** (`#/search?q=…&licence=permissive`): the address bar follows what you type
  and what you filter, so a search is a link. ⧉ Copy link covers the current view.
- **An update path**: a waiting service worker produces a Reload bar that posts `SKIP_WAITING`; the
  build stamp from `data/version.txt` is shown under More, with the data's age and whether storage is
  actually being written.
- **Storage that can migrate**: schema 2, `sd.v1` upgraded on read, unknown values dropped, refused
  writes surfaced rather than swallowed.
- **A CSP** as a `<meta>` (any host) and a header (Vercel), and scheme-checked row URLs.
- **A URL per view.** `/repo/gatling/gatling/`, `/pack/PD/`, `/role/BE/`, `/area/S1/` are real paths,
  generated as documents by `tools/prerender.py` and routed client-side once the script runs; old
  `#/…` links are rewritten to their path. `docs/SEO.md` is the why and the verification.
- **Three interface languages.** English, French and Spanish under More → Language, remembered, with
  "Automatic" following the browser. Keys are the English strings, so a missing translation falls
  back to readable English; catalogue text stays as authored. `docs/I18N.md` states the boundary.

The story-by-story map — route, code, test and the deliberate limits — is
[`docs/USER-STORIES.md`](../docs/USER-STORIES.md).

`app/tests/ui.test.mjs` drives all of it in jsdom — 86 checks today, including the theme cycle, the
keyboard shortcut, the live region, the tiles, the sigils, the row page and its report link, pasted
search links, copy-link, focus on route change, the storage migration, the three languages and their
coverage test, and a profile exported on one device arriving on another, and that the spotlight is the
data's pick and not a favourite — so a redesign that breaks a promise fails CI.

## How it is built

```
app/
  index.html          shell: header, view container, tab bar
  styles.css          mobile-first, CSS variables, safe-area aware
  core.js             search ranking, capability audit, plan maths — no DOM
  lang.js             GENERATED: the alias and stopword vocabulary from router/search.py
  app.js              rendering, path routing, persistence, event delegation
  sw.js               service worker: shell precache, network-first data
  manifest.webmanifest
  data/catalogue.json GENERATED: 280 rows, 53 roles, 72 areas, 14 packs
  icons/              GENERATED: 192/512 PNG, maskable, SVG
  www/                GENERATED: what Capacitor copies into the APK
  android/            Capacitor project: Gradle, manifest, branded launcher + splash
  tests/              parity.test.mjs, ui.test.mjs, test_bundle.py
```

`tools/build_app.py` regenerates the bundle, the vocabulary, the icons, `www/` and every native
resource. `python3 tools/build_app.py --check` fails CI if any tracked output is stale.

## Tests, and what they do not cover

```console
python3 -m unittest discover -s app/tests -t .   # 8 bundle checks against the CSVs
cd app && npm test                               # 14 parity cases + 121 jsdom UI checks
cd app && npm run test:e2e                       # real Chromium: flows, keyboard, offline, axe
```

- **Parity** is the important one: the JS ranking must produce the same slugs as
  `router/search.py` for fourteen queries, including a nonsense query that must return nothing.
  If someone tunes the Python ranking and forgets the port, the build fails.
- **UI** drives the real app in jsdom — typing, filters, saving, plan status, audit, compare —
  so the screens are exercised without a browser.
- **Browser** (`tests/e2e/`, Playwright + axe) runs the built bundle in Chromium at desktop and Pixel 7
  sizes: it types into search, opens a row page, pastes a search link, cycles the theme, uses `/` from
  another route, changes a plan status and reloads, goes offline and reloads again, checks that a tab
  click hands focus to the new heading, and runs axe (`wcag2a`/`wcag2aa`/`wcag21aa`) on six routes,
  failing on any `serious` or `critical` violation. It needs a downloaded browser, so it lives in the
  CI job `browser`; locally run `npx playwright install --with-deps chromium` first, then
  `npm run test:e2e`. `lighthouserc.json` adds the speed budget (LCP ≤ 2.5 s, CLS ≤ 0.1, TBT ≤ 400 ms,
  accessibility ≥ 0.93) as the CI job `lighthouse`.
- **Not covered:** the CSS is not screenshot-tested, and a Capacitor plugin behaviour (status bar,
  back button) is delegated to the WebView. The APK is built and asserted to contain `index.html`
  and the catalogue, but nobody has run it on a physical device in this repository's CI.

## Data and privacy

No analytics, no accounts, no network calls: the bundle is inside the app. Saved rows, plan status
and the compare list live in `localStorage` on the device. Clearing app storage clears them.
The data is the repository's catalogue, verified on the date shown in the app; licences are what
the GitHub API reported, and the app repeats that qualification on every screen that could be
mistaken for advice.
