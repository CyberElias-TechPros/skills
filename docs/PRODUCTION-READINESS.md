# Production readiness: the complete roadmap

Audited against the tree on **2026-12-12** (merge commit `8de9838` for PR #2). Every claim below is
either a file in this repository, a command that can be pasted, or a thing no amount of code here can
prove — and the third kind is labelled as such.

> **The rule of this document:** a task is done when a command prints the expected output, or a
> screenshot/console page shows the expected state. "It should work" is not a status.

**Status 2026-12-12.** In this tree: the five trust pages and the footer links, `security.txt`
generation, security headers, password reset + email verification (with tests), the deploy assets and
`docs/OPERATIONS.md`, Dependabot, the monthly refresh, and the API 36 / AGP 8.9 upgrade. Still
external — a domain (so `baseUrl` can be set), a host, a Play account, a keystore, live Stripe keys and
SMTP credentials. Nothing below that is code has been done, and nothing below that needs an account can
be.

Read it in this order if you are in a hurry: [§0 status](#0-where-it-stands-today) →
[§2 critical path](#2-critical-path-and-calendar) → [§10 go/no-go](#10-phase-p7--the-gono-go-gate) →
[§15 five things](#15-if-you-only-do-five-things-this-week).

---

## 0. Where it stands today

There are **three shippable things** in this repository and **two distribution channels**. They have
different blockers, and treating them as one "launch" is how launches slip.

| # | Surface | What ships | Code state | Production state | The blocker, in one line |
|---|---|---|---|---|---|
| A | **Catalogue site** (`app/www`) | 423 documents, 267 rows, 14 packs, 53 roles, 72 areas | Green: 57 Python tests, 127 UI, 14 parity, 46 browser tests | **Not deployed** | `site.config.json` has `"baseUrl": ""`, so canonicals are relative and no sitemap exists; nothing is hosted |
| B | **Android app** (`app/android`) | APK / AAB, Capacitor 6.2 shell over the same bundle | Debug APK builds in CI | **Cannot be submitted today** | `targetSdkVersion = 34`; Play has required **API 36** for new apps and updates since 2026-08-31, and the extension window closed 2026-11-01 |
| C | **Planner product** (`python3 -m planner serve`) | Accounts, plans, shares, sign-offs, Stripe billing | 257 planner tests + a 13-step live e2e | **Runs, not operable** | No host, no TLS, no email (so no password reset), no backups, no security headers, no monitoring |
| D | **Python package** (`pip install .`) | `skillrouter`, `skillrouter-mcp` | 36 router tests | **Not published** | No PyPI release (optional; the repo works from a checkout) |
| E | **Plugin** (`/plugin marketplace add`) | 13 skills | Generated and checked in CI | **Publishable as-is** | Nothing but a republish tag; GitHub is the marketplace |

### The ten gates, and their present colour

| Gate | Test | Now |
|---|---|---|
| G1 **Deployable** | A clean checkout builds byte-identical artifacts | 🟢 proven by `build_app.py --check`, `--check` on plugin/atlas |
| G2 **Reachable** | Public host, TLS, correct headers, no mixed content | 🔴 nothing hosted |
| G3 **Correct** | The commit deployed is the commit CI passed | 🟡 CI green; no deploy wiring yet |
| G4 **Cached** | Immutable assets, revalidating shell, SW update proven | 🟢 by test, 🔴 unproven in the wild |
| G5 **Discoverable** | Sitemap submitted, canonicals absolute, rich results valid | 🔴 blocked on G2 + `baseUrl` |
| G6 **Installable** | Signed AAB with a stable cert, listing approved | 🔴 blocked on API 36 + keystore + account |
| G7 **Operable** | Backups restored, alerts firing, runbooks written | 🔴 none of it exists for C |
| G8 **Lawful** | Privacy/terms/refunds/data-safety published at URLs | 🟡 written in `docs/`, not published |
| G9 **Payable** | Live Stripe purchase, refund, failed-payment path all exercised | 🔴 test-mode only |
| G10 **Sustainable** | A dated cadence with an owner, not a promise | 🟡 workflows exist; cadence undocumented |

### Gap register (every gap below maps to a phase step)

| ID | Gap | Where it lives | Phase |
|---|---|---|---|
| G-01 | `baseUrl` empty → relative canonicals, no sitemap | `site.config.json` | P2.1 |
| G-02 | Nothing is hosted; Vercel project `skills-directory` exists and is empty | external | P2.3 |
| G-03 | No domain, DNS zone, or TLS | external | P1.1–1.2 |
| G-04 | Deploy workflows inert (secrets absent) | `.github/workflows/deploy.yml`, `cloudflare-pages.yml` | P2.12 |
| G-05 | Privacy policy is a repo file, not a URL | `docs/PRIVACY.md` | P5.1 |
| G-06 | No terms, refunds, security.txt, accessibility statement | — | P5.2–5.6 |
| G-07 | **`targetSdk 34`; Play requires API 36** | `app/android/variables.gradle` | P3.1 |
| G-08 | 16 KB page-size support unverified (updates blocked from 2027-02-01) | `app/android` | P3.2 |
| G-09 | No release keystore; signed job skipped; only debug APK exists | secrets | P3.4 |
| G-10 | No screenshots, feature graphic, or 512 icon for the listing | `store/listing/` | P3.11 |
| G-11 | No Play account/identity verification; 14-day closed test not started | external | P3.9, P3.15 |
| G-12 | Planner product sends **no** security headers | `planner/product/server.py` | P4.8 |
| G-13 | No password reset, no email verification, no transactional email | planner | P4.9–4.10 |
| G-14 | Rate limits are per process; one process only | `planner/product/auth.py` | P4.13 |
| G-15 | No automated backup, no restore drill, no offsite copy | external | P4.5–4.6 |
| G-16 | Health endpoint exists but nothing watches it | `planner/product/server.py` | P4.15 |
| G-17 | Stripe test-mode only; refunds and tax undecided | `planner/product/billing.py` | P4.11–4.12 |
| G-18 | Catalogue dated 2026-12-10; 45-day freshness; quarterly refresh can lag by weeks | `app/data/catalogue.json`, `refresh.yml` | P8.2 |
| G-19 | No dependency-update automation | `.github/` | P8.3 |
| G-20 | No DPA/subprocessor list; NDPA/GDPR roles undecided | `docs/PRIVACY.md` | P5.7–5.8 |
| G-21 | Planner UI never accessibility-audited | `planner/product/web` | P5.6 |
| G-22 | No incident runbooks, no rollback procedure, no status page | — | P6.4–6.6 |
| G-23 | No release tags for the web; CHANGELOG has an "Unreleased" section | `CHANGELOG.md` | P7.2 |
| G-24 | Play Data safety / content rating never mapped to the actual app | external | P3.12 |
| G-25 | Catalogue refresh workflow re-verifies 280 slots quarterly but no freshness alarm | `refresh.yml` | P8.2 |

---

## 1. What "production ready" means here

Ten gates, each with **one** piece of evidence. If you cannot produce the evidence, the gate is open,
regardless of how good the code is.

| Gate | Evidence that closes it |
|---|---|
| G1 Deployable | `python3 tools/build_app.py --check` → `app bundle is current (462 files)` on a clean clone |
| G2 Reachable | `curl -sI https://<host>/repo/gatling/gatling/` → `200` + `cache-control: no-cache` + CSP present |
| G3 Correct | The deployed commit's SHA equals the SHA of a green `validate` run; recorded in the release note |
| G4 Cached | Two deploys, one browser: the "new version" prompt appears and the reload serves the new shell |
| G5 Discoverable | Search Console shows the sitemap as *Success* with **417** discovered URLs |
| G6 Installable | `apksigner verify --print-certs` shows the release cert; Play Console shows the release **Live** |
| G7 Operable | A restore from last night's backup into a scratch DB passes `PRAGMA integrity_check` |
| G8 Lawful | `https://<host>/privacy/` and `/terms/` return 200 with the same text a store reviewer sees |
| G9 Payable | One real card purchase, one refund, one failed payment, all reconciled in the DB |
| G10 Sustainable | The cadence table in §11 has dates in a calendar, not intentions in a doc |

---

## 2. Critical path and calendar

```
P0 baseline (2h)
  └─ P1 domain + DNS + mail (4h, day 1) ──────────────┐
       ├─ P2 static site live (6h, day 2) ── G2,G4,G5  │
       │    └─ P5 legal pages live (6h, week 1) ── G8 ─┤
       └─ P4 planner operable (45h, weeks 2–5) ── G7,G9 │
            └─ P6 monitoring (8h, week 5) ── G10 ──────┤
  P3 Android (30h work, ~5 weeks calendar) ── G6 ───────┘
       API 36 upgrade → keystore → listing → 14-day closed test → review
                                     └─ P7 go/no-go (4h, after the slowest item)
```

| Phase | Active work | Calendar | Depends on | Can run in parallel with |
|---|---|---|---|---|
| P0 Baseline | 2 h | day 0 | — | — |
| P1 Name/DNS/mail | 4 h | day 1 (+24 h DNS) | domain purchase | — |
| P2 Static site | 6 h | day 2 | P1 | P4 |
| P3 Android | 30 h | **5 weeks** (API 36 work + 14-day test + review) | P1 (privacy URL), P5.1 | P2, P4 |
| P4 Planner | 45 h | weeks 2–5 | P1, P4.9 code | P3, P5 |
| P5 Legal | 6 h + counsel | weeks 1–3 | P1 | everything |
| P6 Operations | 8 h | week 5 | P2, P4 | — |
| P7 Go/no-go | 4 h | week 6 | all | — |
| P8 Sustainment | ongoing | — | P7 | — |

**Total: ~105 hours of work, ~6 calendar weeks** at 20 h/week, with the Play closed-test clock being
the only thing that cannot be compressed. Start P3.1 (API 36) on day 3 even though the listing comes
later — the 14 days only start once a compliant build is on a closed track.

---

## 3. Phase P0 — Freeze the baseline (2 h, day 0)

Goal: know exactly what you are shipping, and be able to return to it.

- **P0.1** `git checkout main && git pull` — confirm `8de9838` is HEAD.
- **P0.2** `python3 tools/build_app.py --check` → must print `app bundle is current (462 files)`.
  If it does not, the checkout is stale: run `python3 tools/build_app.py` and diff before proceeding.
- **P0.3** Full local sweep, in this order (matches CI):
  ```console
  python3 -m unittest discover -s tests -v
  python3 -m unittest discover -s directory/tests
  python3 -m unittest discover -s router/tests
  python3 -m unittest discover -s planner/tests -t .
  python3 -m unittest discover -s app/tests -t .
  cd app && npm test && cd ..
  PATH=/tmp/lint/bin:$PATH ./bin/lint
  ```
  Expected: 37 app unittests, 121+14 node checks, 257 planner, 36 router, 17 directory, lint
  `Success: no issues found in 5 source files`.
- **P0.4** Tag the baseline you will roll back to:
  ```console
  git tag -a web-2026-12-12 -m "baseline: bundle 466 files, 423 documents"
  git push origin web-2026-12-12
  ```
- **P0.5** Record the bundle digest so a deploy can be compared to a build:
  ```console
  sh tools/vercel_build.sh
  tar -C app/www -cf - . | sha256sum | tee /tmp/bundle.sha256
  ```
  Expected tail: `bundle: 431 files, 4037 KB`. Keep the digest in the release note.
- **P0.6** Confirm the four things that are deliberately absent, so nobody "fixes" them later:
  no analytics, no third-party script, no runtime network call in the app, no server for the catalogue.
  (`grep -rn "http" app/www/index.html` should show only canonical/OG URLs.)

**Exit:** a tag, a digest, and a green sweep recorded somewhere you will look again.

---

## 4. Phase P1 — Own the name and the mailbox (4 h, day 1)

Goal: one origin, one canonical host, and addresses that can receive a password reset and a
vulnerability report.

- **P1.1 Buy the domain.** `.com` or `.dev`; enable auto-renew and registrar lock *at purchase*, not
  later. Budget: ~$12/yr. Put the renewal date in the calendar with a 30-day reminder.
- **P1.2 Put DNS at Cloudflare (free plan).**
  - Add the site; copy the two nameservers to the registrar.
  - `dig NS <domain> +short` → the two Cloudflare nameservers.
  - Decide the canonical host now: apex or `www`. Recommendation: **apex** for the catalogue,
    `www` 301s to apex.
  - Proxy status: **DNS only (grey cloud) at first**, so the origin's own TLS and headers are what you
    verify. Turn the proxy on only after P2.4 passes (otherwise you are debugging Cloudflare's cache,
    not your own).
- **P1.3 Email DNS, before any mail is sent.** Even if you only need `privacy@` and `security@`:
  - `MX` to your provider (or a forwarding service).
  - `TXT @ "v=spf1 include:<provider> -all"`.
  - Provider DKIM `CNAME`/`TXT` records.
  - `TXT _dmarc "v=DMARC1; p=none; rua=mailto:dmarc@<domain>; adkim=s; aspf=s"` — `p=none` while
    testing, `p=quarantine` once the planner sends real mail (P4.10).
  - Verify: send a mail to a Gmail address, `Show original` → SPF **pass**, DKIM **pass**, DMARC **pass**.
- **P1.4 Create the four addresses**: `privacy@`, `security@`, `support@`, `abuse@`. They must be
  monitored; an unread `security@` is worse than none.
- **P1.5 Set the origin in code and commit it:**
  ```console
  echo '{"baseUrl": "https://<domain>"}' > site.config.json
  python3 tools/build_app.py
  grep -c "<loc>" app/www/sitemap.xml          # expect 417
  grep -o 'rel="canonical" href="[^"]*"' app/www/repo/gatling/gatling/index.html
  ```
  The canonical must be absolute and must match the URL form Play/search will see (with or without
  trailing slash — see P2.5).
- **P1.6** Add `docs/OPERATIONS.md` with: domain, registrar, renewal date, DNS provider, mail provider,
  host, and who holds each account. One page, five rows. It is the first thing you will want at 2 a.m.

**Exit:** `dig` answers, mail authenticates, `site.config.json` has the origin, and the sitemap exists
with 416 URLs.

---

## 5. Phase P2 — Put the catalogue on the internet (6 h, day 2)

Goal: the 423 documents are served, cached correctly, discoverable, and prove they survive a redeploy.

### 5.1 Build and verify before touching a host

- **P2.1.1** `python3 tools/build_app.py --check` → current.
- **P2.1.2** `python3 -m http.server 8099 --directory app/www` and check locally:
  ```console
  curl -s  localhost:8099/repo/gatling/gatling/ | grep -E "<title>|canonical|ld\+json" | head
  curl -s  localhost:8099/sitemap.xml | grep -c "<loc>"
  curl -sI localhost:8099/repo/gatling/gatling/ | grep -i cache-control
  curl -s  localhost:8099/robots.txt
  ```
  A plain file server does not apply `_headers`; that is expected. Content and canonicals are what you
  are checking here.
- **P2.1.3** No-JavaScript check: DevTools → Settings → Debugger → *Disable JavaScript*, reload
  `/repo/gatling/gatling/`. The licence, state and date must be readable as text. This is the G5 claim.

### 5.2 Choose the host — one, not both

| Option | When it is right | Cost | Notes |
|---|---|---|---|
| **Vercel, git import** | You want zero secrets and deploys on push | Free (Hobby; check the commercial-use terms) | `vercel.json` already sets output `app/www`, build `sh tools/vercel_build.sh`, no install |
| **Vercel, workflow upload** | You want the deployed bytes to be exactly the CI-verified folder | Free tier | Needs `VERCEL_TOKEN`, `VERCEL_ORG_ID`, `VERCEL_PROJECT_ID` |
| **Cloudflare Pages** | You want the same host as DNS, and `_headers` enforced | Free | `npx wrangler pages deploy app/www --project-name skills-directory` |

Do **not** put Cloudflare in front of Vercel on day one: two caches, two header sources, one confusing
bug. If you later do, DNS-only first, verify, then Full (strict).

- **P2.2.1 Vercel git route:** vercel.com/new → import the repo → Framework **Other** → Root
  **repository root** → Build `sh tools/vercel_build.sh` → Output `app/www` → Install **empty** →
  deploy.
- **P2.2.2 Vercel CLI route:** `npx vercel link` (writes `.vercel/project.json`), then
  `npx vercel deploy --prod`. Read `orgId`/`projectId` out of that file for P2.12.
- **P2.2.3 Cloudflare route:** `npx wrangler pages project create skills-directory --production-branch main`
  then `npx wrangler pages deploy app/www --project-name skills-directory`.
- **P2.2.4 Attach the domain.** Apex `A`/`AAAA`/`CNAME` as the host instructs; `www` → 301 → apex.
  Wait for the certificate; `curl -sI https://<domain>/ | head -1` → `HTTP/2 200`.

### 5.3 The header and cache matrix — check every row

Read the exact stamp first: `grep -o 'app.js?v=[^"]*' app/www/index.html | head -1`.

| Request | Expected `cache-control` | Why |
|---|---|---|
| `/` | `no-cache` | shell must revalidate |
| `/index.html` | `no-cache` | same document |
| `/sw.js` | `no-cache` | a cached worker cannot update itself |
| `/repo/gatling/gatling/` | `no-cache` | data-dated pages |
| `/<asset>?v=<stamp>` | `public, max-age=31536000, immutable` | stamped URLs are new per build |
| `/sitemap.xml`, `/robots.txt` | default/short | changes with the build |

- **P2.3.1** Loop it:
  ```console
  for u in / /index.html /sw.js /repo/gatling/gatling/ "/app.js?v=<stamp>"; do
    printf '%s  ' "$u"; curl -sI "https://<domain>$u" | grep -i '^cache-control' | tr -d '\r'
  done
  ```
  Any mismatch is a deploy bug, not a documentation bug. `vercel.json` and `app/www/_headers` must
  agree; `app/tests/test_headers.py` proves they do in the repo.
- **P2.3.2** Security headers on the same URLs: `Content-Security-Policy` (no `unsafe-eval`),
  `X-Frame-Options: DENY`, `Permissions-Policy`, `Referrer-Policy`.
  ```console
  curl -sI https://<domain>/ | grep -iE 'content-security|x-frame|permissions-policy|referrer'
  ```
- **P2.3.3** TLS: `curl -sI https://<domain>` with no `-k` must succeed; check the certificate chain at
  ssllabs.com → A or A+. HTTP must 301 to HTTPS.
- **P2.3.4** HSTS: only after HTTPS is proven on every subdomain you will ever use. Add
  `Strict-Transport-Security: max-age=31536000; includeSubDomains` (no `preload` until you are sure).

### 5.4 Path shape: one URL per page, no duplicates

`vercel.json` sets `cleanUrls: true`, while canonicals and the sitemap use trailing slashes.

- **P2.4.1** Compare the two forms:
  ```console
  curl -sI https://<domain>/repo/gatling/gatling  | head -3
  curl -sI https://<domain>/repo/gatling/gatling/ | head -3
  ```
  Record which returns 200 and which redirects. The canonical/sitemap form must be the 200 one.
- **P2.4.2** If both return 200 with the same content, fix it: pick trailing-slash-200 and make the
  other a 308, or drop `cleanUrls`. Re-run `python3 -m unittest discover -s app/tests -t .` after any
  change to the build or headers.
- **P2.4.3** Confirm `/search` is `Disallow`ed in `robots.txt` and absent from the sitemap.

### 5.5 Service worker and the second deploy

- **P2.5.1** Load the site, DevTools → Application → Service Workers: one worker **activated**;
  Cache Storage holds `sd-shell-v*`; the precache list URLs match the stamped URLs in `index.html`.
- **P2.5.2** Go offline (DevTools → Network → Offline), reload `/`. The app must render from cache,
  including a row page reached by click.
- **P2.5.3** Make a trivial change (e.g. a typo in `app/i18n.js`), rebuild, deploy. In the old tab the
  "new version" prompt must appear; clicking it reloads into the new shell. If it does not, the stamp
  or the worker is wrong — stop and fix before telling anyone the URL.
- **P2.5.4** Hard-reload once and confirm the new content is served (this proves the network-first
  catalogue is not stuck).

### 5.6 Discovery and previews

- **P2.6.1 Google Search Console:** add a **Domain** property; verify by the DNS TXT record (survives
  host changes); submit `https://<domain>/sitemap.xml`; expect *Success* and **417** discovered URLs.
- **P2.6.2** URL Inspection on `/repo/gatling/gatling/` → *Test live URL* → the rendered HTML shows the
  licence and the 2026-12-10 date **without** JavaScript.
- **P2.6.3** Rich Results Test on the same URL: `SoftwareSourceCode` + `BreadcrumbList` detected, zero
  errors. Test `/` for `WebSite` + `ItemList`.
- **P2.6.4** Bing Webmaster Tools → *Import from Search Console* (one click, same sitemap).
- **P2.6.5** Link preview: paste a row URL into a chat that unfurls links. It must show the repository
  name and licence, not "Skills Directory". If it shows the generic card, `og:title`/`og:image` are
  wrong or the URL is not absolute.
- **P2.6.6** Check the OG image resolves: `curl -sI "$(curl -s https://<domain>/repo/gatling/gatling/ | grep -o 'property="og:image" content="[^"]*"' | cut -d'"' -f4)" | head -1`.

### 5.7 Lighthouse, on the real URL, once

- **P2.7.1** `npx lighthouse https://<domain>/ --preset=desktop --only-categories=performance,accessibility,best-practices,seo --chrome-flags="--headless=new --no-sandbox" --output=json --output-path=lh.json`
- **P2.7.2** Read it: accessibility ≥ 0.93, performance ≥ 0.85, best-practices ≥ 0.90, SEO ≥ 0.95,
  LCP ≤ 2.5 s, CLS ≤ 0.1, TBT ≤ 400 ms. These are the budgets in `lighthouserc.json`; production must
  not be worse than CI.
- **P2.7.3** Run the same on a row page (`/repo/gatling/gatling/`) — a different template, different
  result.

### 5.8 Make deploys repeatable, then roll back once on purpose

- **P2.8.1** Choose one: git import (no secrets) **or** the workflow. If the workflow:
  ```console
  gh secret set VERCEL_TOKEN --body "<token>"
  gh secret set VERCEL_ORG_ID --body "<orgId>"
  gh secret set VERCEL_PROJECT_ID --body "<projectId>"
  gh workflow run deploy.yml
  gh run watch
  ```
  Cloudflare equivalent: `CLOUDFLARE_API_TOKEN`, `CLOUDFLARE_ACCOUNT_ID`.
- **P2.8.2** Confirm the workflow is no longer "inert with a notice": the run has a real deploy step
  and the site's `ETag`/build id changes.
- **P2.8.3** **Roll back deliberately.** Redeploy the previous tag (`git checkout web-2026-12-12`,
  build, deploy), verify the old build id is live, then return to `main`. A rollback you have never
  performed is a plan, not a capability.
- **P2.8.4** Write the two commands into `docs/OPERATIONS.md`:
  deploy = `git push` (or `gh workflow run deploy.yml`); rollback = redeploy the previous tag.

**Exit P2:** G2, G4, G5 closed; a rollback rehearsed; the URL shareable.

---

## 6. Phase P3 — Ship the Android app (30 h work, ~5 weeks calendar)

Goal: a signed AAB with a stable certificate, installed by strangers, approved by Play.

### 6.1 Unblock it first: Play now requires API 36

This is the finding that changes the schedule. Google's rule, in force since 2026-08-31: **new apps
and updates must target Android 16 (API 36)**; the extension ran only to 2026-11-01. Current tree:
`compileSdkVersion = 34`, `targetSdkVersion = 34`, Capacitor `^6.2.0`.

- **P3.1.1** Upgrade the toolchain, not just the number:
  ```console
  cd app
  npm install @capacitor/core@latest @capacitor/android@latest @capacitor/cli@latest
  npx cap migrate          # follow the printed manual steps; do not skip Android 16 notes
  npx cap sync android
  ```
- **P3.1.2** Set `compileSdkVersion = 36` and `targetSdkVersion = 36` in
  `app/android/variables.gradle`; raise the Android Gradle Plugin and Gradle wrapper to versions the
  Capacitor release supports (the migrate output names them). Leave `minSdkVersion = 22` alone unless a
  dependency forces it.
- **P3.1.3** `cd app/android && ./gradlew clean assembleDebug` → `BUILD SUCCESSFUL`.
- **P3.1.4** Prove the manifest, not the file:
  ```console
  aapt dump badging app/android/app/build/outputs/apk/debug/app-debug.apk | grep -E "targetSdk|sdkVersion"
  ```
  Expect `targetSdkVersion:'36'`.
- **P3.1.5** Android 16 behaviour pass on a real/emulated API 36 device, because three defaults changed:
  edge-to-edge (no opt-out; check the header and tab bar are not under the system bars), predictive back
  (`onBackPressed` is no longer called — verify back from a row returns to results), and large screens
  (≥600 dp ignores portrait lock — open on a tablet, check the layout does not stretch absurdly).
- **P3.1.6** 16 KB page size: check the built APK's native libs (`zipalign -c -P 16 -v 4 <apk>` or
  Play's *Pre-launch report* warning). Updates without it are blocked from **2027-02-01**. Fix by using
  a Capacitor/AGP pair that ships 16 KB-aligned libs; re-check after every Capacitor major.

### 6.2 The key that cannot be replaced

- **P3.2.1** Generate the keystore **once**, on a machine you control:
  ```console
  keytool -genkeypair -v -keystore app/android/release.keystore \
    -alias skills -keyalg RSA -keysize 4096 -validity 10000 \
    -dname "CN=CyberElias TechPros, O=CyberElias TechPros, C=NG"
  ```
- **P3.2.2** Back it up **three** ways before building anything: encrypted archive in a password
  manager's file store, an offline USB copy, and a sealed printed copy of the password. Losing it means
  the app can never be updated.
- **P3.2.3** Register the certificate SHA-256 fingerprint (`keytool -list -v`) in
  `docs/OPERATIONS.md`. Every future upload must match it.
- **P3.2.4** CI secrets, then verify the job actually signs rather than skipping:
  ```console
  base64 -w0 app/android/release.keystore > /tmp/ks.b64
  gh secret set SKILLS_KEYSTORE_BASE64 < /tmp/ks.b64
  gh secret set SKILLS_KEYSTORE_PASSWORD --body "<storepass>"
  gh secret set SKILLS_KEY_ALIAS --body "skills"
  gh secret set SKILLS_KEY_PASSWORD --body "<keypass>"
  rm /tmp/ks.b64
  gh workflow run android.yml
  ```
  The `signed release` job must run `apksigner verify --print-certs` and print the expected fingerprint.

### 6.3 Version, build, verify

- **P3.3.1** Bump `versionCode` to **3** and `versionName` to **1.3.0** in
  `app/android/app/build.gradle`; bump `version` in `app/package.json` to match.
- **P3.3.2** Update `store/listing/en-US/changelog.txt` so it describes *this* build, not 1.2.0.
- **P3.3.3** `python3 tools/build_app.py --check` → current (a stale bundle must not ship).
- **P3.3.4** `sh tools/build_apk.sh release` → both artifacts exist:
  `app/android/app/build/outputs/bundle/release/app-release.aab` and
  `.../apk/release/app-release.apk`.
- **P3.3.5** `apksigner verify --print-certs app/android/app/build/outputs/apk/release/app-release.apk`
  → same SHA-256 as P3.2.3.
- **P3.3.6** Install the release APK on a real phone (`adb install -r`), **airplane mode on**, and
  exercise: search, a row, a pack, plan progress persistence, audit, language switch, theme switch,
  back navigation, app restart (state survives).
- **P3.3.7** `adb logcat | grep -i chromium` during a session: no console errors, no blocked CI.

### 6.4 Play Console, in the order that avoids rework

- **P3.4.1** Register the developer account ($25 one-time) and complete **identity verification**
  immediately — it can take days, and nothing else works until it clears. Prefer an **organisation**
  account: it removes the 12-tester gate below.
- **P3.4.2** Create the app: name `Skills Directory`, package `com.cyberelias.skills` (this cannot
  change later), app vs game = app, free, default language en-US.
- **P3.4.3** Set up **Play App Signing** (Google holds the app-signing key; you keep the upload key).
  Upload the first AAB to **Internal testing** (≤100 testers) and confirm it installs.
- **P3.4.4** Fill **App content**, which is where most first submissions stall:
  - Privacy policy URL: `https://<domain>/privacy/` (must be live — P5.1).
  - App access: all functionality available without login.
  - Ads: no ads.
  - Content rating: complete the IARC questionnaire (reference: no user content, no ads, no purchases).
  - Target audience: 13+ or 18+ (it is professional reference material; do not pick "children").
  - News app: no.
  - **Data safety**: "No data collected, no data shared" — true because the app has no network calls,
    no analytics, no accounts. This declaration must match `docs/PRIVACY.md` word for word in meaning.
  - Government app: no. Financial features: no.
- **P3.4.5** Store listing assets — the part code cannot make:
  - App icon **512×512 PNG** (32-bit, no alpha), feature graphic **1024×500**.
  - At least **2 phone screenshots**, 1080×1920 portrait, from a real device, light **and** dark:
    1. search with a real query and results, 2. a row page with licence/state/date, 3. plan with
    partial progress, 4. audit after running, 5. More with language picker. (The exact list is in
    `store/listing/README.md`.)
  - Optional but worth it: 7" and 10" tablet screenshots, since Android 16 ignores portrait locks.
- **P3.4.6** Copy the texts from `store/listing/en-US/` — `title.txt` (≤30), `short_description.txt`
  (≤80), `full_description.txt` (≤4000). Do not add claims the data cannot support (no "best", no
  "AI", no user numbers).
- **P3.4.7** Run the **Pre-launch report** on the internal build; fix every crash and every
  accessibility warning it reports (it uses real devices you do not have).
- **P3.4.8** Pricing & distribution: free, all countries you can support, contains ads = no.

### 6.5 The 14-day gate (personal accounts only)

- **P3.5.1** Create a **Closed testing** track and a tester list (email list or Google Group). Internal
  testing does **not** count.
- **P3.5.2** Recruit **16–20** testers so two opt-outs do not drop you below 12; share the **opt-in
  link**, not the store link — an install without opt-in counts for nothing.
- **P3.5.3** Day 1 = the day the twelfth tester has opted in. Keep a table: name, opt-in date, days
  active. Fourteen **continuous** days from each tester's own date.
- **P3.5.4** Give testers a task list (search, save a row, mark a plan area, run the audit, switch
  language) and one feedback channel. Keep a log: bug → fix → build number. You will be asked to
  summarise this when you apply.
- **P3.5.5** Ship 1–2 closed-track updates from real feedback. Not a requirement; it is the evidence
  the production-access form asks for.
- **P3.5.6** Apply for **production access** from the Dashboard, answering from the log. Review usually
  takes ≤7 days, sometimes longer — do not set a launch date at day 15.

### 6.6 Release, then watch

- **P3.6.1** Production release with a **staged rollout**: 10% → 48 h → 50% → 48 h → 100%. Halt on any
  new crash cluster.
- **P3.6.2** Watch **Android vitals** (crash rate, ANR) for 72 h; the app is a WebView, so a JS error is
  a blank screen, not a stack trace — also check the "Reviews" for "white screen".
- **P3.6.3** Tag the release (`git tag -a android-1.3.0`) and attach the AAB/APK to a GitHub release.
- **P3.6.4** Optional: F-Droid needs a reproducible build recipe and no proprietary blobs; the APK is a
  candidate, but budget a day and expect review latency.
- **P3.6.5** Calendar the next target-API deadline (API 37 expected 2027) and the 16 KB deadline
  (2027-02-01). Put both in `docs/OPERATIONS.md`.

**Exit P3:** G6 closed — a listing a stranger can install, with a certificate you can still sign with in
five years.

---

## 7. Phase P4 — Make the planner product operable (45 h, weeks 2–5)

Goal: a server you can lose at 3 a.m. and restore by 4. This is the phase with the most work and the
most ways to be quietly wrong.

### 7.1 A process, a disk, a proxy

- **P4.1.1** Provision a small VPS (2 vCPU / 2 GB is ample for SQLite and one process) or a
  container host. Region: closest to the users you actually have.
- **P4.1.2** Base hardening: `apt update && apt upgrade`, a non-root `planner` user, SSH keys only
  (`PasswordAuthentication no`), `ufw allow 22,80,443`, unattended-upgrades on.
- **P4.1.3** Install Python 3.12, create `/srv/planner`, `python3 -m venv .venv`,
  `.venv/bin/pip install .` from the release tag.
- **P4.1.4** Run it under systemd:
  ```ini
  # /etc/systemd/system/planner.service
  [Unit]
  Description=planner product
  After=network.target

  [Service]
  User=planner
  WorkingDirectory=/srv/planner
  EnvironmentFile=/etc/planner.env
  ExecStart=/srv/planner/.venv/bin/python -m planner serve --port 8080 --db /var/lib/planner/planner.db
  Restart=always
  RestartSec=2
  NoNewPrivileges=true
  PrivateTmp=true
  ProtectSystem=strict
  ProtectHome=true
  ReadWritePaths=/var/lib/planner

  [Install]
  WantedBy=multi-user.target
  ```
  `systemctl daemon-reload && systemctl enable --now planner && systemctl status planner`.
- **P4.1.5** TLS at Caddy (it renews certificates itself):
  ```
  planner.<domain> {
    encode zstd gzip
    header {
      Strict-Transport-Security "max-age=31536000; includeSubDomains"
      X-Content-Type-Options nosniff
      Referrer-Policy strict-origin-when-cross-origin
      X-Frame-Options DENY
    }
    reverse_proxy 127.0.0.1:8080
  }
  ```
- **P4.1.6** Prove the proxy tells the app it is HTTPS, because the session cookie is `Secure` only when
  it believes so: open DevTools → Application → Cookies → the session cookie has `Secure`, `HttpOnly`,
  `SameSite=Lax`. If `Secure` is missing, `X-Forwarded-Proto` is not reaching the app.
- **P4.1.7** `/etc/planner.env`, `chmod 600`, owned by root:
  ```
  PLANNER_ENV=production
  PLANNER_ALLOWED_ORIGINS=https://planner.<domain>
  STRIPE_SECRET_KEY=sk_live_...
  STRIPE_PRICE_ID=price_...
  STRIPE_WEBHOOK_SECRET=whsec_...
  PLANNER_PRICE_AMOUNT=1200
  PLANNER_PRICE_CURRENCY=usd
  ```
  Never `PLANNER_ALLOW_DEV_BILLING` here — with `PLANNER_ENV=production` it refuses to boot, which is
  the correct behaviour, not a bug to work around.
- **P4.1.8** `curl -s https://planner.<domain>/api/health` → version + build stamp; `curl -sI` shows the
  Caddy headers. `curl -s https://planner.<domain>/api/config` must **not** leak keys (check the body).

### 7.2 A database you can restore

- **P4.2.1** Confirm the durability settings actually applied:
  `sqlite3 /var/lib/planner/planner.db "PRAGMA journal_mode; PRAGMA foreign_keys;"` → `wal`, `1`.
  (`db.py` sets WAL; verify the deployed file, do not trust the source.)
- **P4.2.2** Backups, nightly, with integrity checks and an offsite copy:
  ```bash
  #!/bin/sh
  # /usr/local/bin/planner-backup
  set -eu
  stamp=$(date +%F)
  sqlite3 /var/lib/planner/planner.db ".backup '/var/backups/planner-$stamp.db'"
  sqlite3 "/var/backups/planner-$stamp.db" "PRAGMA integrity_check;" | grep -qx ok
  gzip -9 "/var/backups/planner-$stamp.db"
  rclone copy "/var/backups/planner-$stamp.db.gz" remote:planner-backups/
  find /var/backups -name 'planner-*.db.gz' -mtime +30 -delete
  ```
  `crontab -e` (as root): `15 3 * * * /usr/local/bin/planner-backup >> /var/log/planner-backup.log 2>&1`
- **P4.2.3** Retention: 30 daily, 12 monthly (copy the 1st elsewhere), plus the provider's versioning.
  RPO = 24 h; if that is too much, run it hourly — the file is small.
- **P4.2.4** **Restore drill, now, not later:**
  ```console
  rclone copy remote:planner-backups/planner-2026-12-13.db.gz /tmp/
  gunzip -c /tmp/planner-2026-12-13.db.gz > /tmp/restore.db
  sqlite3 /tmp/restore.db "PRAGMA integrity_check; select count(*) from users; select count(*) from versions;"
  PLANNER_ENV=dev .venv/bin/python -m planner serve --port 8099 --db /tmp/restore.db
  curl -s localhost:8099/api/health
  ```
  Log in with a real account from the restored copy. Until this succeeds, you have no backup.
- **P4.2.5** Put the RTO/RPO numbers and the drill date in `docs/OPERATIONS.md`; repeat quarterly.
- **P4.2.6** Migrations are forward-only and self-applying (`PRAGMA user_version`). Rule: **take a
  backup before every deploy that touches `db.py`**, because a rollback of code does not roll back a
  schema.

### 7.3 Security headers and the missing account-recovery path

- **P4.3.1** The product server sends no security headers today. Add one response wrapper in
  `planner/product/server.py` that sets, on every response:
  `X-Content-Type-Options: nosniff`, `Referrer-Policy: strict-origin-when-cross-origin`,
  `X-Frame-Options: DENY`, `Content-Security-Policy: default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'`,
  `Cache-Control: no-store` on `/api/*`, and HSTS when the request is HTTPS.
- **P4.3.2** Add tests that fail without them — in `planner/tests/test_product.py`, one assertion per
  header on `/`, `/api/health`, and an authenticated API path. Then `python3 -m unittest discover -s
  planner/tests -t .` stays green at 257+.
- **P4.3.3** Verify in the wild: `curl -sI https://planner.<domain>/ | grep -iE 'content-security|x-frame|x-content-type|referrer|strict-transport'`.
- **P4.3.4 The account-recovery hole.** There is no password reset and no email verification, so a user
  who forgets a password is locked out permanently, and registration accepts any string with an `@`.
  Build it before charging anyone:
  - Table `password_resets(id, user_id, token_hash, expires_at, used_at)`; store only a SHA-256 of a
    `secrets.token_urlsafe(32)` token.
  - `POST /api/auth/forgot` → always `200 {"ok": true}` (no account enumeration), rate-limited
    (`3/hour/email`, `10/hour/IP`), token valid 30 min, single use.
  - `POST /api/auth/reset` → verify token, set new password, mark used, **invalidate all sessions** for
    that user, write an `auth` event.
  - Table `email_tokens` + `users.email_verified_at`; verification mail on register; a flag (not a
    hard block) until verified, so a mail outage cannot lock everyone out.
  - Tests: expired token, reused token, wrong user, enumeration, session invalidation, rate limit.
- **P4.3.5** Session hygiene, verified rather than assumed: TTL is finite, logout clears the cookie,
  deleting the account kills sessions, and a password change kills the others. Add a test per sentence.

### 7.4 Transactional email

- **P4.4.1** Pick a provider (Postmark, Resend, SES, or your VPS provider's mail). Add the sending
  domain, publish DKIM + SPF, then ramp DMARC `p=none` → `quarantine` after a week of clean reports.
- **P4.4.2** From-addresses: `no-reply@` for reset/verification, `support@` for replies. A real
  `Reply-To` prevents "no-reply" support tickets.
- **P4.4.3** Send the reset mail only after the token is committed; a mail whose token does not exist is
  worse than no mail. Log the provider message id against the event.
- **P4.4.4** Test with a real mailbox on Gmail and Outlook: lands in inbox (not spam), links work on
  mobile, token expires correctly.

### 7.5 Money, in live mode

- **P4.5.1** Stripe: create the product "Planner Pro", a recurring price (the code defaults to $12/mo;
  set `PLANNER_PRICE_AMOUNT`/`PLANNER_PRICE_CURRENCY` to match the price you actually create), and copy
  the live `price_id`.
- **P4.5.2** Webhook endpoint `https://planner.<domain>/api/billing/webhook`, subscribed to at least:
  `checkout.session.completed`, `customer.subscription.created|updated|deleted`,
  `invoice.payment_failed`, and (for refunds) `charge.refunded`. Copy the signing secret into
  `STRIPE_WEBHOOK_SECRET`. The code already verifies the signature and dedupes by event id.
- **P4.5.3** Local rehearsal before live:
  ```console
  stripe listen --forward-to localhost:8080/api/billing/webhook
  stripe trigger checkout.session.completed
  ```
  Then a live-mode **test purchase with a real card you control**, a refund, and a cancelled
  subscription. Watch the DB: `tier`, `subscription_status`, and the `event` rows for each step.
- **P4.5.4 Decide the refund policy and make the code match it.** `billing.py` handles subscription
  cancellation and failed payments; a `charge.refunded` event currently changes nothing. Either add the
  handler (downgrade immediately, prorated or not) or state in the terms that refunds are manual and
  processed within N days. Undecided is the only wrong answer.
- **P4.5.5 Tax and receipts:** enable Stripe Tax (or state prices are inclusive and you handle it), turn
  on receipt emails, and set the business details Stripe prints on invoices. Check one invoice PDF from
  a real purchase.
- **P4.5.6 Dunning:** Stripe's retry schedule plus your `invoice.payment_failed` handler (which drops to
  `free` / `past_due`). Decide whether access ends at first failure or after retries; make the terms
  say it.
- **P4.5.7** Customer portal (`/api/billing/portal`) smoke test: a live subscriber can open it, update a
  card, and cancel; come back and confirm the app reflects `free`.

### 7.6 Abuse, capacity, and the one-process reality

- **P4.6.1** Rate limits are in memory. **One process is the supported deployment**; write that in
  `docs/OPERATIONS.md` next to the systemd unit so nobody "scales" it by adding `--workers 4`.
- **P4.6.2** Verify the limits fire: 7 registrations from one IP → the 7th is refused
  (`PLANNER_REGISTER_LIMIT=6`); 6 bad logins → locked for the window.
- **P4.6.3** Add a registration guard for disposable domains only if abuse appears; a blocklist is a
  maintenance cost, and email verification (P4.3.4) already raises the price of a fake account.
- **P4.6.4** Load test the cheap path, not the AI path:
  `hey -n 2000 -c 20 https://planner.<domain>/api/health` and `-c 5` on `/api/skills`. Record p95.
  Then test the expensive path once with a real model key, and note the timeout/queue behaviour.
- **P4.6.5** Set a request timeout in Caddy (`reverse_proxy` timeouts) longer than the slowest plan but
  shorter than a browser's patience; a hung request must not hold a worker forever.
- **P4.6.6** Robots: `Disallow: /` for `planner.<domain>` unless you intend the product's pages to rank.
  A private tool indexed by Google is a support problem.

### 7.7 See it, alert on it

- **P4.7.1** Log to stdout, let journald keep 14 days:
  `journalctl -u planner -n 200 --no-pager`. Confirm one line per request with method, path, status, ms.
- **P4.7.2** Uptime checks from two regions on `/api/health`, 60 s interval, alert to email + phone.
- **P4.7.3** Disk alert at 80% (the DB and journals share a disk), memory alert, and a **backup-missing**
  alert (dead-man's switch: ping a monitoring URL from the backup script; alert if silent for 26 h).
- **P4.7.4** Certificate expiry check (Caddy renews, but a failed renewal is silent until the browser
  screams). Days-left alert at 14.
- **P4.7.5** Error visibility: at minimum, count 5xx per hour and alert on any. A Sentry-style service is
  optional; if you add one, it is server-side only and must not put a script in the product's pages
  (the CSP has no room for it, and the app's "no third-party" rule is a feature).
- **P4.7.6** A weekly glance: top 20 IPs by request count, 4xx rate, registration count, Stripe failed
  payments. Fifteen minutes; it is how you notice a scrape or a broken form before a user does.

### 7.8 Disaster recovery, written before it is needed

- **P4.8.1** Write the four scenarios and the first five commands for each: disk lost, DB corrupt,
  bad deploy, leaked secret. `docs/OPERATIONS.md`, one screen each.
- **P4.8.2** A leaked `STRIPE_SECRET_KEY`: roll it in Stripe, update `/etc/planner.env`, restart, verify
  checkout, check the webhook secret still matches.
- **P4.8.3** A leaked session: rotate the cookie signing/secret material if any, force logout by
  deleting session rows (`sqlite3 ... "delete from sessions"` — verify the table name first), confirm
  users must log in again.
- **P4.8.4** Rebuild-from-zero drill once: new VPS, same systemd unit, restore last night's backup, point
  DNS, confirm within the RTO you wrote down.

**Exit P4:** G7 and G9 closed; a user who forgets a password is not lost; a backup has been restored;
a live purchase, refund, and failed payment have all been seen.

---

## 8. Phase P5 — Legal, privacy, and the pages reviewers open (6 h + counsel)

Goal: every URL a store reviewer, a customer, or a regulator clicks returns 200 and is true.

- **P5.1 Publish the privacy policy at a URL.** `docs/PRIVACY.md` is the text; it needs a page.
  - **P5.1.1** Generate `/privacy/` in the static build (a Markdown → HTML step in `tools/prerender.py`,
    excluded from `noindex`), so it shares the host, the headers and the cache rules.
  - **P5.1.2** Add a test in `app/tests/test_prerender.py`: `/privacy/` exists, is indexable, and its
    canonical is absolute. `--check` must stay green.
  - **P5.1.3** `curl -s https://<domain>/privacy/ | grep -i "no analytics\|localStorage"` → the claims are
    the same ones the app actually keeps.
  - **P5.1.4** Put the URL in the Play listing *and* the repo's `SECURITY.md`/README.
- **P5.2 Terms of service** at `/terms/`: what the product is, what it is not (not legal advice, not a
  security guarantee), acceptable use, IP/licence, limitation of liability, governing law (Nigeria),
  contact. Same generation path as P5.1.
- **P5.3 Refund policy** at `/refunds/`, matching P4.5.4 exactly. A one-paragraph mismatch between the
  page and the code is a chargeback.
- **P5.4 `/.well-known/security.txt`**: `Contact: mailto:security@<domain>`, `Expires:` (12 months),
  `Preferred-Languages: en`, `Canonical:`. Add it to the build and a test that it exists.
- **P5.5 Licence and attribution page** at `/licences/`: code MIT, docs/catalogue CC BY 4.0, vendored
  skills MIT with `THIRD-PARTY-NOTICES.md`, and the sentence that a catalogue copy must keep the date.
  A generated page can link the existing file rather than duplicating it.
- **P5.6 Accessibility statement** at `/accessibility/`: WCAG 2.2 AA as the target, what has been tested
  (axe in Chromium on the catalogue, 46 browser tests, both themes), what has not (the planner product's
  UI), and a contact for barriers. Then fix the gap: run axe against `planner.<domain>` and file what it
  finds.
- **P5.7 Planner data-protection pack**: a DPA template, the subprocessor list (host, Stripe, mail
  provider, backup storage), retention per data type, and the DSR path (export + delete already exist —
  cite the tests).
- **P5.8 Registrations, honestly assessed:** Nigeria's NDPA 2023 may require registration as a data
  controller of major importance if you process personal data at scale; GDPR needs an Art. 27
  representative if you market to the EU without an establishment. **Ask a lawyer**; the roadmap's job
  is to make sure the question is asked before revenue, not after.
- **P5.9 Store declarations match reality:** Data safety "no data collected"; privacy URL live; content
  rating answers consistent with an offline reference app. Re-read them after any feature change
  (the moment the Android app gains a network call, this declaration becomes false).
- **P5.10 Counsel review** of privacy + terms + refunds, one pass, before the first euro/dollar.

**Exit P5:** G8 closed; every URL in the Play listing, the repo, and the footer returns 200.

---

## 9. Phase P6 — Operate it (8 h, week 5)

Goal: when it breaks, the first five minutes are a checklist, not a panic.

- **P6.1 Monitoring matrix** (write it as a table): surface → check URL → interval → threshold → who is
  told. Minimum rows: catalogue home, a row page, sitemap, planner `/api/health`, planner login page,
  Stripe webhook (last successful event age), backup age, disk, certificate days-left, Play vitals.
- **P6.2 Status page.** Cheapest honest version: a static page on *different* infrastructure (or the
  host's status product) with three states. It must not share a failure domain with the thing it
  reports on.
- **P6.3 Alert routing.** One address that rings, one that does not. Test both by breaking something on
  purpose (stop the service for two minutes) and confirming the alert arrives and clears.
- **P6.4 Runbooks**, each one screen in `docs/OPERATIONS.md`:
  - **RB-1 catalogue down** — check host status, redeploy last tag, verify 5 URLs, post status.
  - **RB-2 bad catalogue data** — how to remove a row (`directory/`, rebuild, `--check`, deploy), and
    the sentence to put in the changelog.
  - **RB-3 planner down** — `systemctl status`, `journalctl -u planner -n 200`, disk, then restart; if
    the DB is the cause, restore (P4.2.4).
  - **RB-4 payment webhook failing** — Stripe dashboard → events → resend; check signature secret; the
    DB's `webhook_seen` prevents double-application.
  - **RB-5 key or secret exposed** — rotate, redeploy, invalidate sessions, check access logs, notify.
  - **RB-6 Play release rejected** — read the policy reason, fix, re-upload with a higher `versionCode`;
    never argue with the console in public.
- **P6.5 Change management without bureaucracy:** every deploy has a commit SHA, a CHANGELOG line, and a
  post-deploy smoke test (5 URLs + one login). If any fails, roll back first and diagnose after.
- **P6.6 Incident template:** start time, impact, detection, actions with timestamps, root cause, what
  changes. Postmortem within 72 h for anything users noticed; blameless, one page.
- **P6.7 Access inventory:** every account (registrar, DNS, host, Stripe, Play, mail, GitHub, PyPI), who
  can log in, 2FA on all of them, recovery codes stored offline. A production system is only as strong
  as its weakest mailbox.
- **P6.8 Cost guardrails:** budget alert at 1.5× current spend; know which line item would surprise you
  (egress, AI tokens, Stripe fees). Review monthly.

---

## 10. Phase P7 — The go/no-go gate

Half a day. Everything below must be true at the same moment; a checklist with one "not yet" is a "no".

| # | Check | Evidence |
|---|---|---|
| 1 | Deployed commit = green commit | SHA in deploy log = SHA of green `validate` run |
| 2 | Build is current | `python3 tools/build_app.py --check` on that SHA |
| 3 | Canonicals absolute, sitemap 416 | `grep -c "<loc>" app/www/sitemap.xml` |
| 4 | Headers matrix passes | the P2.3.1 loop output |
| 5 | Second deploy seen by the SW | the P2.5.3 prompt |
| 6 | Search Console sitemap Success | screenshot |
| 7 | Rich results valid | screenshot, 0 errors |
| 8 | Privacy/terms/refunds live | `curl -sI` × 3 → 200 |
| 9 | Play listing Live (or explicitly deferred with a date) | Play Console |
| 10 | Signature matches the registered fingerprint | `apksigner verify --print-certs` |
| 11 | Planner health + headers | `curl -sI` + `/api/health` |
| 12 | Restore drill passed this quarter | restore log + integrity_check |
| 13 | Backup age < 26 h | script log |
| 14 | Alerts tested both ways | the P6.3 test |
| 15 | Live purchase + refund + failed payment reconciled | Stripe events + DB rows |
| 16 | Password reset works end to end | a real mailbox |
| 17 | Data safety matches the build | listing vs `docs/PRIVACY.md` |
| 18 | Runbooks exist for all six scenarios | `docs/OPERATIONS.md` |
| 19 | Rollback rehearsed on both surfaces | P2.8.3 + P4.2.6 |
| 20 | Cost and cadence owned by a named person | `docs/OPERATIONS.md` |
| 21 | Release tagged and CHANGELOG dated | `git tag`, `CHANGELOG.md` |
| 22 | Nothing in the tree is "temporary" | `git status` clean; no uncommitted env files |

**Sign-off block** (append to the release note): date, commit, bundle digest, cert fingerprint, who
checked, and the one thing still knowingly imperfect.

---

## 11. Phase P8 — Staying production-ready

Production readiness decays. This is the schedule that stops it.

| Cadence | Task | Command / place | Why |
|---|---|---|---|
| Every deploy | `--check`, suites, smoke 5 URLs, watch 24 h | P0.3, P2.3.1 | the bundle is the product |
| Weekly | uptime + backup log + cert days + Play vitals | monitoring dashboards | catch slow failures |
| Weekly | scan 5xx and top IPs | `journalctl`, access log | abuse and breakage |
| Monthly | dependency audit | `pip-audit`, `npm audit`, `ruff`/`mypy` | drift is silent |
| Monthly | OS patches | `unattended-upgrades` + reboot window | a kernel CVE is not in your tests |
| Monthly | catalogue freshness | see P8.2 | the whole claim is dated |
| Quarterly | full re-verify + PR | `refresh.yml` (`verify.py` → `build.py` → `report --write`) | keeps 267 rows true |
| Quarterly | restore drill | P4.2.4 | an untested backup is a rumour |
| Quarterly | accessibility + Lighthouse on live URLs | P2.7 | regressions are invisible |
| Quarterly | access review, 2FA, tokens | P6.7 | people leave, tokens don't |
| Annually | domain, certs, keystore register, Play API level, Stripe API version | `docs/OPERATIONS.md` | the deadlines that bite |
| Annually | privacy/terms review + subprocessor list | P5.7 | law and vendors change |
| Annually | licence audit of vendored skills and catalogue | `THIRD-PARTY-NOTICES.md` | attribution is a legal obligation |

- **P8.1 Tag every release** (`web-YYYY-MM-DD`, `android-x.y.z`) so rollback has a target.
- **P8.2 Fix the freshness gap.** The catalogue says `generated: 2026-12-10`; the 45-day claim goes
  stale on **2027-01-24**, while `refresh.yml` runs quarterly (next **2027-01-01**, then **2027-04-01**)
  — leaving ~9 weeks where the page is technically out of date.
  - **P8.2.1** Change the cron to monthly (`0 6 1 * *`) if API quota allows; the workflow already opens a
    PR with the diff.
  - **P8.2.2** Add a build-time warning when `generated` is older than 45 days (not a test failure — a
    failure blocks unrelated work; a warning plus a calendar reminder is honest).
  - **P8.2.3** Make the app and the pages say "verified N days ago" next to the date, so the staleness is
    visible instead of hidden.
- **P8.3 Add `.github/dependabot.yml`** for `pip` (root), `npm` (`/app`), and `github-actions`; group
  patch updates weekly; require the full suite, not just a version bump.
- **P8.4 Keep a decision log** in `CHANGELOG.md`: every change that affects a claim (a row removed, a
  privacy sentence changed, a licence reclassified) gets a line and a date.
- **P8.5 Re-read `SECURITY.md`** after any scope change; an out-of-date threat model is worse than none.

---

## 12. What cannot be proven from this workspace

Say these out loud rather than discovering them on launch day:

1. **Play submission** — needs an account, identity verification, 12 testers for 14 days, and a review.
2. **Live hosting** — needs a domain, DNS, and a host account; the Vercel project exists and is empty.
3. **Stripe live mode** — needs live keys, a real card, and a business profile; test mode proves the code
   path, not the money.
4. **Signed APK** — needs a keystore whose password only the owner holds; CI proves the signing *step*.
5. **Search Console / Bing** — needs a verified property and time.
6. **A real device** — emulators miss WebView quirks, battery, and the keyboard; the P3.3.6 checklist is
   for a phone in a hand.
7. **Legal sufficiency** — a lawyer decides NDPA/GDPR applicability; this repo names the regimes, it does
   not answer for them.
8. **Uptime after launch** — monitoring proves it was up, not that it will stay up.
9. **Catalogue truth after 2026-12-10** — every row's licence/state is a dated claim; only a re-verify
   refreshes it.
10. **Planner model quality** — `PLANNER_AI_BASE_URL` may be absent; without a key the product honestly
    returns a framework draft, and no test here can tell you whether a real model's plan is good.

---

## 13. Risk register

| Risk | Likelihood | Impact | Mitigation | Owner |
|---|---|---|---|---|
| Play rejects the build for target API | **Certain today** (34 < 36) | App cannot ship | P3.1 upgrade before anything else | dev |
| Keystore lost or password forgotten | Low | **Permanent** | P3.2.2 three copies, fingerprint register | owner |
| Password reset absent → lockouts, refunds, support load | High | High | P4.3.4 before charging | dev |
| SQLite corruption / disk loss | Medium | High | P4.2 backups + quarterly drill | dev |
| Stripe webhook misconfigured → paid users get nothing | Medium | High | P4.5.2–4.5.3, resend runbook | dev |
| Catalogue goes stale and the claim quietly becomes false | **High** (45-day clock) | Medium | P8.2 monthly refresh + visible age | dev |
| Rate limits bypassed by a restart or a second worker | Low | Medium | Shared SQLite window (`rate_limits`, schema v4); tested across two limiter instances and a reopened store | mitigated |
| Domain/cert expiry | Low | High | auto-renew, 30-day reminder, days-left alert | owner |
| Privacy page drifts from behaviour (e.g. an analytics snippet added later) | Medium | High (legal) | P5.9 re-check per release; CSP forbids third-party scripts | owner |
| Android 16 behaviour break (edge-to-edge, predictive back) | Medium | Medium | P3.1.5 device pass before the closed test | dev |
| 16 KB page size blocks updates in Feb 2027 | Medium | High | P3.1.6 check after every Capacitor major | dev |
| Accessibility regression on live pages | Medium | Medium | quarterly axe/Lighthouse, budgets in CI | dev |

---

## 14. Effort and cost

| Item | Hours | Notes |
|---|---|---|
| P0 baseline | 2 | |
| P1 domain/DNS/mail | 4 | + up to 24 h propagation |
| P2 static site | 6 | includes the rollback rehearsal |
| P3 Android (incl. API 36 upgrade) | 30 | + 14-day test + ≤7-day review |
| P4 planner | 45 | 12 of those are the reset/verification feature + tests |
| P5 legal pages | 6 | + counsel |
| P6 operations | 8 | |
| P7 go/no-go | 4 | |
| **Total** | **~105 h** | ~6 calendar weeks at 20 h/week |

| Recurring cost | Approx. | Notes |
|---|---|---|
| Domain | $10–15/yr | auto-renew |
| DNS + CDN (Cloudflare free) | $0 | |
| Static host | $0 | Vercel Hobby; check commercial terms if you sell |
| Play Console | $25 once | organisation account avoids the 12-tester gate |
| VPS (2 vCPU/2 GB) + volume | $5–10/mo | |
| Transactional email | $0–15/mo | free tiers cover reset mail at this scale |
| Offsite backup | $1–6/mo | |
| Monitoring | $0 | free tiers, two regions |
| Stripe | 2.9% + $0.30 | per successful charge, region-dependent |
| Legal review | $0–800 | one pass |

---

## 15. If you only do five things this week

1. **Set `baseUrl` and deploy the static bundle** — a day's work turns 423 invisible documents into a
   site with a sitemap. (P1.5 → P2.)
2. **Publish `/privacy/` at a real URL** — it unblocks the Play listing and is the only legal page a
   reviewer will definitely open. (P5.1.)
3. **Start the API 36 upgrade today, and generate the keystore today** — those are the two long-lead
   items; the 14-day closed test cannot start until both exist. (P3.1, P3.2.)
4. **Back up the planner DB and restore it once** — the only step that turns "we have data" into "we
   have data we can get back". (P4.2.)
5. **Add password reset + email verification before the first payment** — otherwise your first support
   ticket is someone who cannot log in and cannot be helped. (P4.3.4.)

---

## Appendix A — Planner environment reference

| Variable | Required in production | Purpose |
|---|---|---|
| `PLANNER_ENV=production` | yes | refuses dev billing; enables production behaviour |
| `PLANNER_ALLOWED_ORIGINS` | if >1 hostname | CORS/origin checks |
| `STRIPE_SECRET_KEY` | for payments | live key only on the server |
| `STRIPE_PRICE_ID` | for payments | the recurring price |
| `STRIPE_WEBHOOK_SECRET` | for payments | signature verification |
| `PLANNER_PRICE_AMOUNT` / `PLANNER_PRICE_CURRENCY` | optional | must match the Stripe dashboard |
| `PLANNER_FREE_CREDITS` | optional | default 3 |
| `PLANNER_REGISTER_LIMIT` | optional | per-IP registrations per window (default 6) |
| `PLANNER_AI_BASE_URL` + model list | optional | a keyless local gateway; absent = framework drafts |

Never set `PLANNER_ALLOW_DEV_BILLING` where anyone but you can reach the server.

## Appendix B — Copy-paste verification sheet

```console
# repo truth
python3 tools/build_app.py --check
grep -c "<loc>" app/www/sitemap.xml
python3 -m unittest discover -s app/tests -t .
PATH=/tmp/lint/bin:$PATH ./bin/lint

# site
curl -sI https://<domain>/repo/gatling/gatling/ | grep -iE 'HTTP/|cache-control|content-security'
curl -s  https://<domain>/robots.txt
curl -s  https://<domain>/sitemap.xml | grep -c "<loc>"
curl -s  https://<domain>/repo/gatling/gatling/ | grep -o 'rel="canonical" href="[^"]*"'
curl -s  https://<domain>/privacy/  | grep -ic "localStorage\|analytics"

# planner
curl -s  https://planner.<domain>/api/health
curl -sI https://planner.<domain>/ | grep -iE 'content-security|x-frame|x-content-type|strict-transport'
sqlite3 /var/lib/planner/planner.db "PRAGMA journal_mode; PRAGMA integrity_check;"
systemctl status planner --no-pager
journalctl -u planner -n 50 --no-pager

# android
aapt dump badging app/android/app/build/outputs/apk/release/app-release.apk | grep -E "targetSdk|versionCode"
apksigner verify --print-certs app/android/app/build/outputs/apk/release/app-release.apk
```
