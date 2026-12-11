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

**Releasing.** Pushing a tag that starts with `v` builds the APK and uploads it to the matching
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

`app/tests/ui.test.mjs` drives all of it in jsdom — 45 checks today, including the theme cycle, the
keyboard shortcut and the live region — so a redesign that breaks a promise fails CI.

## How it is built

```
app/
  index.html          shell: header, view container, tab bar
  styles.css          mobile-first, CSS variables, safe-area aware
  core.js             search ranking, capability audit, plan maths — no DOM
  lang.js             GENERATED: the alias and stopword vocabulary from router/search.py
  app.js              rendering, routing, persistence, event delegation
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
cd app && npm test                               # 14 parity cases + 26 jsdom UI checks
```

- **Parity** is the important one: the JS ranking must produce the same slugs as
  `router/search.py` for fourteen queries, including a nonsense query that must return nothing.
  If someone tunes the Python ranking and forgets the port, the build fails.
- **UI** drives the real app in jsdom — typing, filters, saving, plan status, audit, compare —
  so the screens are exercised without a browser.
- **Not covered:** the CSS is not screenshot-tested, and a Capacitor plugin behaviour (status bar,
  back button) is delegated to the WebView. The APK is built and asserted to contain `index.html`
  and the catalogue, but nobody has run it on a physical device in this repository's CI.

## Data and privacy

No analytics, no accounts, no network calls: the bundle is inside the app. Saved rows, plan status
and the compare list live in `localStorage` on the device. Clearing app storage clears them.
The data is the repository's catalogue, verified on the date shown in the app; licences are what
the GitHub API reported, and the app repeats that qualification on every screen that could be
mistaken for advice.
