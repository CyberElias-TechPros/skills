"""The app's own AI skill atlas: what an agent must know to build and run *this* product.

The 13 domain masters in `skills/` answer "how does this discipline work". This file answers a
different question: "what does that discipline mean here, in this repository, with these files, these
gates and these failure modes". Each entry becomes one `skills/atlas/<slug>/SKILL.md` through
`tools/build_atlas.py`, with at least ten verified source repositories drawn from the catalogue.

Rules for editing:

- Every `gates` command must exist and be runnable from the repository root.
- Every `files` path must exist; the atlas test fails otherwise.
- `areas` must be real planning-area ids — they decide which sources are ranked first.
- Keep the prose imperative. A skill is a procedure, not an essay.
"""
from __future__ import annotations

# The pack codes come from directory/data/verification.csv via app/data/catalogue.json.
SKILLS: list[dict] = [
    {
        "slug": "product-discovery-and-scope",
        "title": "Product discovery, scope and acceptance",
        "pack": "PD",
        "areas": ["S1", "P1", "P3", "P4"],
        "master": "product-discovery",
        "keywords": ["discovery", "interview", "research", "requirements", "prd", "spec"],
        "purpose": (
            "Turn a vague request into a scoped slice with user stories, acceptance criteria, explicit "
            "non-goals and a release order — and say no to the parts that do not earn their place."
        ),
        "when": [
            "A feature request arrives without acceptance criteria.",
            "Two people disagree about what 'done' means.",
            "A release is growing and nobody can name what was cut.",
        ],
        "context": [
            "The product's own planning vocabulary lives in `app-planning/`: 72 areas, each with a "
            "purpose, requirement, acceptance test, risks and an accountable role.",
            "`planner/` turns an idea plus answers into a gated plan; `planner/diff.py` diffs "
            "versions, so a scope change is a reviewable object rather than a conversation.",
            "The catalogue's promise is dated and checkable: any claim added to it must carry the same "
            "kind of evidence (`app/data/catalogue.json` → `v`).",
        ],
        "procedure": [
            "Write the job in one sentence a stranger could repeat, then list the three things this "
            "slice refuses to be (non-goals).",
            "Name the user, the trigger and the observable outcome; if the outcome is not observable, "
            "it is a feature, not a story.",
            "Give every story an acceptance line that a test could encode, and a failure line that says "
            "what the user sees when it goes wrong.",
            "Slice by risk first: the part that could invalidate the design ships before the polish.",
            "Map the slice to planning areas in `app-planning/` and mark the conditional ones whose "
            "trigger does not fire — an unmarked conditional area is an unowned risk.",
            "Record the decision and its date in the plan; the diff is the changelog.",
        ],
        "gates": [
            "python3 -m unittest discover -s planner/tests -t .",
            "python3 tools/build_atlas.py --check",
        ],
        "anti": [
            "Acceptance criteria that restate the implementation ('a button exists') instead of the "
            "outcome.",
            "A 'phase 2' list with no owner, no date and no trigger — that is a wish, not scope.",
            "Discovery that never kills anything: if nothing was cut, the research did not happen.",
        ],
    },
    {
        "slug": "ux-flows-and-states",
        "title": "UX flows, states and error design",
        "pack": "UX",
        "areas": ["P2", "P6", "P7"],
        "master": "ux-ui-design",
        "keywords": ["design", "ux", "ui", "usability", "wireframe", "prototype", "state"],
        "purpose": (
            "Design the whole path — entry, empty, loading, error, success, return — so no user meets a "
            "blank screen or an unexplained failure."
        ),
        "when": [
            "Adding a view, a dialog or a destructive action.",
            "A flow can fail (network, permission, validation) and nobody has drawn the failure.",
            "Users return to a half-finished task and cannot tell where they were.",
        ],
        "context": [
            "The catalogue app is a single page with hash-and-path routes; every view has a "
            "prerendered twin, so the no-JavaScript state must also read correctly "
            "(`tools/prerender.py`).",
            "The planner product is a hash-routed SPA (`planner/product/web/app.js`); it already "
            "toasts, strips return parameters and focuses the new heading on route change — keep those "
            "invariants when adding views.",
            "Action handlers are looked up by `data-action`; a button with no handler is a dead end and "
            "`app/tests/ui.test.mjs` will not catch it for you.",
        ],
        "procedure": [
            "Draw the state table before the screen: entry, empty, loading, partial, error, success, "
            "return, and the signed-out case.",
            "Decide what the user can do in every error state; an error without a next action is a "
            "dead end.",
            "Make destructive actions name their object and offer undo or a typed confirmation.",
            "Preserve the user's input across the sign-in wall and across a failed submit.",
            "Write the copy first: if the sentence is unclear, the flow is unclear.",
            "Walk it with the keyboard only, then with a screen reader, then at 200% zoom.",
        ],
        "gates": [
            "cd app && npm test",
            "python3 -m unittest discover -s app/tests -t .",
        ],
        "anti": [
            "A spinner where the layout is known — use a skeleton, or nothing at all.",
            "Toasting an error and leaving the form disabled; always restore the control.",
            "Confirm dialogs that ask 'are you sure?' without naming what will be lost.",
        ],
    },
    {
        "slug": "accessibility-conformance",
        "title": "Accessibility conformance (WCAG 2.2 AA)",
        "pack": "A11Y",
        "areas": ["P9"],
        "master": "accessibility",
        "keywords": ["accessibility", "a11y", "wcag", "aria", "screen reader", "contrast", "axe"],
        "purpose": (
            "Make every surface operable without a mouse, comprehensible without sight and stable at "
            "200% zoom — then prove it with automated checks and one manual pass."
        ),
        "when": [
            "Any UI change, before review.",
            "Before a store submission, a public-sector sale or an accessibility statement.",
            "A complaint or audit finding names a barrier.",
        ],
        "context": [
            "The catalogue ships a skip link, one `h1`, labelled controls, `aria-live` toasts and a "
            "route-change focus move; `app/tests/ui.test.mjs` asserts several of them.",
            "Both surfaces must keep `prefers-reduced-motion` and `prefers-color-scheme` working; the "
            "theme toggle is a real control, not decoration.",
            "Automated coverage exists for the catalogue (`axe` in `directory/audit/`); the planner "
            "product has none, so a manual pass is the only coverage there today.",
        ],
        "procedure": [
            "Run the automated pass, then assume it found at most a third of the barriers.",
            "Keyboard-walk the flow: focus order, visible focus, no traps, Escape closes overlays.",
            "Check names: every control has an accessible name; icon-only buttons carry `aria-label`.",
            "Check announcements: async results and errors reach `role=\"status\"`/`aria-live`.",
            "Check contrast at 4.5:1 for body text and 3:1 for large text and UI boundaries.",
            "Test at 200% zoom and 320px width; nothing may require horizontal scrolling to read.",
        ],
        "gates": [
            "cd app && npm test",
            "python3 directory/audit/scan.py app planner --fail-on-high-code",
        ],
        "anti": [
            "`aria-label` on a non-interactive div instead of a real button.",
            "Placeholder text used as the only label.",
            "Removing the focus ring because it looks untidy.",
        ],
    },
    {
        "slug": "frontend-performance",
        "title": "Frontend performance and budgets",
        "pack": "FE",
        "areas": ["T7", "P5"],
        "master": "frontend-engineering",
        "keywords": ["performance", "frontend", "bundle", "lighthouse", "react", "vue", "web"],
        "purpose": (
            "Keep the catalogue fast on a mid-range phone on a slow network: small JavaScript, no "
            "third-party scripts, explicit dimensions and a measured budget."
        ),
        "when": [
            "Adding a dependency, a font, an image or a script.",
            "Lighthouse or field data regresses.",
            "A page feels slow before the data arrives.",
        ],
        "context": [
            "The app ships no framework: `app/app.js`, `app/core.js`, `app/i18n.js` are plain ES modules "
            "with a service worker; assets are stamped `?v=<build id>` and cached immutably.",
            "`lighthouserc.json` holds the budgets CI can enforce; the CSP forbids third-party origins, "
            "so an external widget is not a performance trade-off, it is a policy break.",
            "Prerendered pages send real HTML before any script runs; do not move content behind a "
            "client fetch.",
        ],
        "procedure": [
            "Measure first: Lighthouse mobile, then the bundle diff for the route you touched.",
            "Prefer deleting a dependency to lazy-loading it.",
            "Keep the first paint independent of data: the prerendered document is the content.",
            "Give every image explicit width/height and a modern format; icons are SVG.",
            "Defer non-critical work; never block input on analytics — there is none, keep it that way.",
            "Re-measure and record the before/after in the pull request.",
        ],
        "gates": [
            "python3 tools/build_app.py --check",
            "cd app && npm test",
        ],
        "anti": [
            "A font CDN or icon kit — the CSP blocks it, and it breaks offline.",
            "Shipping a framework to render a page that already exists as HTML.",
            "'It feels fine on my laptop' as evidence.",
        ],
    },
    {
        "slug": "offline-first-pwa",
        "title": "Offline-first behaviour and caching",
        "pack": "FE",
        "areas": ["T8", "P5"],
        "master": "frontend-engineering",
        "keywords": ["offline", "service worker", "pwa", "cache", "capacitor", "storage"],
        "purpose": (
            "Keep the catalogue usable with no network, make staleness visible, and never serve a cached "
            "document that lies about its date."
        ),
        "when": [
            "Changing `app/sw.js`, the build stamping or anything cached by URL.",
            "Adding a route or a data file that must exist offline.",
            "A user reports a blank page, an old page or a lost save.",
        ],
        "context": [
            "`app/sw.js` precaches the shell, the catalogue JSON, the icons and the five policy pages; "
            "navigations fall back to `index.html`, other requests serve cache-first with a network "
            "fill.",
            "The build id in `app/www` changes whenever a stamped file changes, so an update is a new "
            "URL; the page offers a reload when a new worker is waiting.",
            "Saved rows, comparison and theme live in `localStorage`; there is no server sync, so an "
            "uninstall is a delete.",
        ],
        "procedure": [
            "Decide per asset: precache, runtime-cache or network-only — and write the reason down.",
            "Version the cache name with the build id, and delete old caches on activate.",
            "Test the three states: fresh install offline, cached visit offline, update available.",
            "Make staleness visible: show the verification date the data actually carries.",
            "Never cache a page that reflects another user's session.",
            "When the schema of local state changes, migrate it or drop it with a message.",
        ],
        "gates": [
            "python3 -m unittest discover -s app/tests -t .",
            "python3 tools/build_app.py --check",
            "cd app && npm test",
        ],
        "anti": [
            "Cache-first for HTML — users get last week's price or policy.",
            "A service worker with no update path: the app is frozen until storage is cleared.",
            "Storing plan data in the catalogue's `localStorage` key namespace.",
        ],
    },
    {
        "slug": "android-release",
        "title": "Android build and store release",
        "pack": "FE",
        "areas": ["D7", "T9"],
        "master": "devops-sre",
        "keywords": ["android", "mobile", "kotlin", "gradle", "capacitor", "play store", "apk"],
        "purpose": (
            "Ship a signed Android build that targets the API level Google requires, survives the "
            "WebView realities and passes the store's policy checks."
        ),
        "when": [
            "Any change under `app/` that should reach the installed app.",
            "A Play Console warning about target API, signing or data safety.",
            "Before a production track rollout.",
        ],
        "context": [
            "Capacitor wraps the same `app/www` bundle; `app/android/variables.gradle` sets min 22, compile "
            "and target 36, and `.github/workflows/android.yml` asserts `targetSdkVersion:'36'`.",
            "The WebView has no download listener: exports use the in-app copy sheet, and share links "
            "use the baked `site-origin` (see `docs/FLOW-AUDIT.md`).",
            "`docs/APK-RELEASE.md` is the owner checklist: keystore, Play Console, data safety, closed "
            "testing for personal accounts (12 testers, 14 days).",
        ],
        "procedure": [
            "Rebuild the web bundle first (`python3 tools/build_app.py`); never hand-edit `app/www`.",
            "Sync Capacitor, then confirm the target SDK assertion still passes.",
            "Build a release APK/AAB with the keystore from the secret store, never from the repo.",
            "Test the WebView-only paths on a device: back button, export, share, install, offline.",
            "Update store listing text, data safety answers and screenshots in the same release.",
            "Keep the mapping file; without it a crash report is unreadable.",
        ],
        "gates": [
            "python3 tools/build_app.py --check",
            "cd app && npm test",
        ],
        "anti": [
            "Bumping `compileSdk` without `targetSdk` — Play checks the target.",
            "Committing a keystore or a `local.properties` with a password.",
            "Testing only in a desktop browser and calling the WebView paths done.",
        ],
    },
    {
        "slug": "api-contract-design",
        "title": "API contracts and error semantics",
        "pack": "BE",
        "areas": ["T4", "T5"],
        "master": "backend-and-apis",
        "keywords": ["api", "rest", "endpoint", "contract", "openapi", "server", "http"],
        "purpose": (
            "Keep the planner's HTTP surface predictable: explicit methods, honest status codes, one "
            "error shape, and no endpoint without a caller."
        ),
        "when": [
            "Adding or changing a route in `planner/product/server.py`.",
            "A client needs a field that does not exist yet.",
            "An error is indistinguishable from an empty result.",
        ],
        "context": [
            "Routing is hand-written regex dispatch in `planner/product/transport.py` and "
            "`planner/product/server.py`; there is no framework, so method and path checks are "
            "explicit and every route must reject the wrong method.",
            "Errors are `HttpError(status, message)` rendered as `{\"error\": ...}`; the SPA maps 401 to "
            "a sign-in redirect and shows the message otherwise.",
            "`HEAD` must answer with headers and no body on both servers; `test_recovery.py` asserts it.",
        ],
        "procedure": [
            "Write the request and response shapes, including the failure codes, before the handler.",
            "Validate types and lengths at the edge; never trust `body.get()` to be the right type.",
            "Choose the status by the client's next action: 400 fix input, 401 sign in, 403 ask the "
            "owner, 404 not found, 409 conflict, 429 wait.",
            "Keep responses additive; removing a field breaks a client you cannot see.",
            "Rate-limit anything that sends mail, spends money or creates rows.",
            "Add a test that calls the route as an anonymous user, a member and an owner.",
        ],
        "gates": [
            "python3 -m unittest discover -s planner/tests -t .",
            "python3 -c \"import planner.product.server\"",
        ],
        "anti": [
            "Returning 200 with `{ok:false}` — monitoring sees success while the user sees failure.",
            "Leaking whether an account exists through a different status code.",
            "A route that accepts any method because the check was forgotten.",
        ],
    },
    {
        "slug": "data-persistence-and-backup",
        "title": "Persistence, migrations and restore drills",
        "pack": "DATA",
        "areas": ["T3", "R9"],
        "master": "backend-and-apis",
        "keywords": ["database", "sql", "sqlite", "postgres", "migration", "backup", "data"],
        "purpose": (
            "Store the planner's data so it can be migrated forward, backed up and actually restored — "
            "with the drill script that proves it."
        ),
        "when": [
            "Changing the schema in `planner/product/db.py`.",
            "Adding a table, an index or a column that existing rows lack.",
            "Before a deploy that touches stored plans, accounts or billing state.",
        ],
        "context": [
            "The product uses SQLite through a thin `Store` class; every write opens a short-lived "
            "connection, and schema setup runs at start-up.",
            "`deploy/planner-backup.sh` and `deploy/restore-drill.sh` exist; a backup that has never "
            "been restored is a hope, not a backup.",
            "Exports are part of the contract: `/api/account/export` must keep working as the schema "
            "grows.",
        ],
        "procedure": [
            "Write the migration as an idempotent step that can run on an empty database and on the "
            "oldest supported one.",
            "Backfill with a bounded batch, then add the constraint — never the other way round.",
            "Index the columns you filter and join on, and check the query plan on a copy.",
            "Take a backup before the deploy, restore it into a scratch copy, and run the suite there.",
            "Record the drill: date, backup id, restore time, what was missing.",
            "Keep personal data out of logs and out of fixtures.",
        ],
        "gates": [
            "python3 -m unittest discover -s planner/tests -t .",
            "python3 -c \"from planner.product.db import Store; print('ok')\"",
        ],
        "anti": [
            "Destructive `ALTER`/`DROP` in the same release as the code that stops using the column.",
            "A backup job that writes into the same volume as the database.",
            "Fixtures copied from production data.",
        ],
    },
    {
        "slug": "security-hardening",
        "title": "Security hardening and threat modelling",
        "pack": "SEC",
        "areas": ["R1", "T5", "T9"],
        "master": "security",
        "keywords": ["security", "threat", "csrf", "xss", "auth", "owasp", "hardening"],
        "purpose": (
            "Keep the promise that the catalogue is inert and the planner protects its users: no "
            "third-party code, no session leaks, no unauthenticated write path."
        ),
        "when": [
            "Any new route, form, cookie, file read or dependency.",
            "A dependency advisory lands.",
            "Before opening the product to a wider audience.",
        ],
        "context": [
            "Both servers send a shared header set from `planner/security.py`: CSP without inline "
            "script, `frame-ancestors 'none'`, nosniff, strict referrer, HSTS only over HTTPS.",
            "Sessions are `SameSite=Lax` cookies checked against the request origin; passwords are "
            "PBKDF2 hashes; rate limits are in memory (one process).",
            "The static app has no server surface, and its CSP forbids third-party origins; keep it "
            "that way rather than adding a widget.",
        ],
        "procedure": [
            "Write the threat model for the change: assets, actors, entry points, what an attacker "
            "gains.",
            "Check the three classics first: authorisation on every object read, injection at every "
            "boundary, secrets in the environment only.",
            "Escape at render, validate at the edge; never build HTML from user strings.",
            "Keep cookies `HttpOnly`, `Secure` behind TLS, `SameSite=Lax` or stricter.",
            "Run the scanners and read their output; a green scan is not a review.",
            "Write the residual risk down where the owner will see it.",
        ],
        "gates": [
            "python3 directory/audit/scan.py directory router tools app planner --fail-on-high-code",
            "python3 -m unittest discover -s planner/tests -t .",
        ],
        "anti": [
            "Trusting `X-Forwarded-Proto` from any client — only from a proxy you control.",
            "An object lookup by id without an ownership check.",
            "Disabling a header to make an embed work.",
        ],
    },
    {
        "slug": "privacy-and-data-protection",
        "title": "Privacy engineering and data protection",
        "pack": "PRIV",
        "areas": ["R2", "R8"],
        "master": "privacy-legal-compliance",
        "keywords": ["privacy", "gdpr", "consent", "dsar", "retention", "pii", "data protection"],
        "purpose": (
            "Collect the least data that works, keep it only as long as needed, honour export and "
            "deletion, and keep the policy text true to the code."
        ),
        "when": [
            "Adding a field, a log line, a cookie or a mail.",
            "Changing retention or deletion behaviour.",
            "Before publishing or materially changing a policy page.",
        ],
        "context": [
            "The catalogue collects nothing: no analytics, no accounts, no network calls at runtime.",
            "The product stores email, password hash, projects, plans, comments, invitations, shares and "
            "billing ids; `/api/account/export` and `DELETE /api/account` are the data rights.",
            "Policy pages are generated from `docs/legal/` by `tools/legal.py`, so the published text "
            "and the source cannot disagree — edit the source, never `app/www`.",
        ],
        "procedure": [
            "Add the field to the data map: purpose, lawful basis, retention, who can read it, where it "
            "goes.",
            "Minimise: derive instead of storing, hash instead of keeping, expire instead of archiving.",
            "Make export and deletion cover the new field in the same change.",
            "Keep personal data out of logs, error messages, URLs and analytics.",
            "Update the policy source and regenerate; check the date on the page.",
            "For a new purpose, ask whether consent is the honest basis or whether the feature should "
            "not ship.",
        ],
        "gates": [
            "python3 tools/build_app.py --check",
            "python3 -m unittest discover -s planner/tests -t .",
        ],
        "anti": [
            "A session cookie that outlives the session for convenience.",
            "Email addresses in server logs 'for debugging'.",
            "A policy page edited in `app/www` — it is regenerated and your edit disappears.",
        ],
    },
    {
        "slug": "licensing-and-attribution",
        "title": "Licensing, attribution and third-party notices",
        "pack": "PRIV",
        "areas": ["R5"],
        "master": "privacy-legal-compliance",
        "keywords": ["license", "licence", "copyright", "attribution", "open source", "mit", "apache"],
        "purpose": (
            "Keep the repository's own licensing coherent (MIT code, CC BY 4.0 docs and data) and keep "
            "every listed repository's licence visible where a reader decides to use it."
        ),
        "when": [
            "Adding a dependency, a vendored skill or a copied paragraph.",
            "Publishing a new page, pack or derived dataset.",
            "A licence class in the catalogue changes.",
        ],
        "context": [
            "`LICENSE` is MIT for code; `LICENSE-docs` is CC BY 4.0 for prose, playbooks, skill content "
            "and catalogue data; `THIRD-PARTY-NOTICES.md` lists what is vendored.",
            "The catalogue records GitHub's reported licence and a class (permissive, weak, strong, "
            "unclear, absent, docs); `unclear` and `absent` rows must never be presented as reusable.",
            "Vendored skills under `skills/<domain>/sources/` carry a provenance header; the curators copied "
            "only MIT content and cited the rest.",
        ],
        "procedure": [
            "Identify the licence of anything you copy before you copy it; if there is none, cite and "
            "link instead.",
            "Keep the attribution with the copy: author, source URL, commit, licence.",
            "Separate code (MIT) from prose and data (CC BY 4.0) in anything you publish.",
            "Update `THIRD-PARTY-NOTICES.md` in the same pull request as the vendored file.",
            "Check the row's licence class before recommending reuse in copy or UI.",
            "Never relicense someone else's work by omission.",
        ],
        "gates": [
            "python3 tools/build_atlas.py --check",
            "python3 tools/build_plugin.py --check",
        ],
        "anti": [
            "'Public on GitHub' treated as 'free to copy'.",
            "A vendored file with the licence header stripped.",
            "Recommending a NOASSERTION row as a drop-in dependency.",
        ],
    },
    {
        "slug": "payments-and-subscriptions",
        "title": "Payments, subscriptions and entitlements",
        "pack": "BE",
        "areas": ["S5", "O5"],
        "master": "backend-and-apis",
        "keywords": ["payment", "stripe", "billing", "subscription", "checkout", "invoice", "pricing"],
        "purpose": (
            "Take money correctly: web-only checkout, idempotent webhooks, entitlements that follow the "
            "truth, and refunds that take access back."
        ),
        "when": [
            "Changing plans, prices, entitlements or the checkout flow.",
            "Adding a webhook event or a customer-portal action.",
            "A payment succeeds but the account does not change — or the reverse.",
        ],
        "context": [
            "`planner/product/billing.py` talks to Stripe over HTTP with no SDK; the webhook verifies "
            "the signature and `apply_event` is idempotent via a seen-events table.",
            "Entitlements live on the user row (`tier`, `subscription_status`), and the API returns "
            "credits and limits from `App.config()`.",
            "Payments are refused from the Android client (`X-Client`) by design: store policy and the "
            "product's own rule.",
        ],
        "procedure": [
            "Model the states first: free, active, past_due, canceled, refunded, disputed.",
            "Make every webhook handler idempotent and tolerant of out-of-order delivery.",
            "Drive entitlements from the stored subscription state, never from the client.",
            "Handle the unhappy paths: failed payment, retried payment, refund, chargeback, cancellation "
            "at period end.",
            "Keep the customer id and subscription id, nothing else; card data never touches the server.",
            "Test with signed payloads and a fake clock, not only with the Stripe dashboard.",
        ],
        "gates": [
            "python3 -m unittest discover -s planner/tests -t .",
            "python3 -m unittest planner.tests.test_product.Billing",
        ],
        "anti": [
            "Granting access from `checkout.session.completed` alone and never revoking it.",
            "Verifying the webhook signature after parsing the body.",
            "A test-mode upgrade path reachable in production.",
        ],
    },
    {
        "slug": "testing-strategy",
        "title": "Test strategy and quality gates",
        "pack": "QA",
        "areas": ["D5"],
        "master": "testing-qa",
        "keywords": ["testing", "test", "pytest", "playwright", "cypress", "coverage", "qa"],
        "purpose": (
            "Put the cheapest test at the right layer, make failures say what broke, and keep the "
            "suite fast enough that people run it."
        ),
        "when": [
            "Fixing a bug (test first), adding a route, or changing generated output.",
            "A test flakes or passes for the wrong reason.",
            "Before a release.",
        ],
        "context": [
            "Python suites live in `planner/tests`, `app/tests`, `directory/tests` and `router/tests`; "
            "each is run from the right directory, and discovery from the root does not work for the "
            "directory suite.",
            "The UI is driven in jsdom (`app/tests/ui.test.mjs`, `planner-product-ui.test.mjs`) with "
            "stubbed `fetch`; Playwright specs exist in `app/tests/e2e` but browsers are not installed "
            "here.",
            "Generated output is tested as output: `test_prerender.py` parses the built HTML, and "
            "`--check` proves the generator is deterministic.",
        ],
        "procedure": [
            "Name the behaviour and the failure it prevents before writing the assertion.",
            "Test the contract at the boundary: status codes, rendered text, file bytes — not private "
            "helpers.",
            "One test, one reason to fail; if the name needs an 'and', split it.",
            "Use real data from the repository (catalogue JSON, fixtures) instead of invented samples "
            "that drift.",
            "For a bug, write the failing test first and keep it.",
            "Make the suite runnable in one command and record the count where docs claim it.",
        ],
        "gates": [
            "python3 -m unittest discover -s planner/tests -t .",
            "python3 -m unittest discover -s app/tests -t .",
            "cd directory && python3 -m unittest discover -s tests",
            "cd app && npm test",
        ],
        "anti": [
            "Snapshotting generated HTML wholesale — a one-word copy change fails forty tests.",
            "Sleeping instead of awaiting a promise.",
            "A test that passes when the feature is removed.",
        ],
    },
    {
        "slug": "release-engineering",
        "title": "Release engineering and change control",
        "pack": "SRE",
        "areas": ["D6", "O6"],
        "master": "devops-sre",
        "keywords": ["ci", "cd", "release", "deploy", "version", "github actions", "rollback"],
        "purpose": (
            "Make every change shippable, reversible and attributable: one command to build, one to "
            "verify, a tag and a rollback that has been tried."
        ),
        "when": [
            "Merging anything that reaches users.",
            "Changing a workflow in `.github/workflows/`.",
            "A deploy goes wrong and the rollback path is improvised.",
        ],
        "context": [
            "Generated artefacts are committed and verified with `--check`; CI runs lint, type-check, "
            "offline tests, router/plugin checks, planner tests and the Android build.",
            "`tools/vercel_build.sh` is the deploy build; `vercel.json` and `_headers` are generated "
            "from one another, so edit the source not the output.",
            "The Android workflow has its own sdkmanager and API-36 assertion; a green Python job does "
            "not imply a green APK.",
        ],
        "procedure": [
            "Land small: one behaviour per pull request, with the test that proves it.",
            "Run the same commands CI runs, in the same order, before pushing.",
            "Bump the version and the changelog in the same commit as the change.",
            "Tag the release only after the deploy is verified, not before.",
            "Know the rollback: previous artefact, previous schema step, who presses the button.",
            "Record what shipped and when, in a place the support desk can read.",
        ],
        "gates": [
            "PATH=/tmp/lint/bin:$PATH ./bin/lint",
            "python3 tools/build_app.py --check",
            "python3 tools/build_plugin.py --check",
            "gh run list --branch arena/a8b66919-skills",
        ],
        "anti": [
            "Force-pushing over a branch that CI is watching.",
            "A 'hotfix' that skips the generator check, leaving committed output stale.",
            "A release note that lists commits instead of user-visible changes.",
        ],
    },
    {
        "slug": "observability-and-incidents",
        "title": "Observability, SLOs and incident response",
        "pack": "SRE",
        "areas": ["O1", "O3", "R9"],
        "master": "devops-sre",
        "keywords": ["monitoring", "observability", "logging", "slo", "incident", "alert", "prometheus"],
        "purpose": (
            "Notice breakage before users report it, tell them the truth during an incident, and leave "
            "a written trace that changes the system."
        ),
        "when": [
            "Adding a route, a background job or an external dependency.",
            "Defining what 'healthy' means for a surface.",
            "During and after an outage.",
        ],
        "context": [
            "Both servers expose `/api/health`; `HEAD` works on both, which is what uptime monitors use.",
            "Logs are stdout lines with method, path and status; there is no third-party APM, by "
            "design — the CSP and the privacy stance rule it out.",
            "`deploy/planner.service`, `deploy/Caddyfile` and `docs/OPERATIONS.md` describe the running "
            "system, the backups and the drills.",
        ],
        "procedure": [
            "Define the user-visible signal (can a reader open a row? can a user sign in?) before the "
            "metric.",
            "Instrument at the edge: status codes, latency, job failures, mail and webhook outcomes.",
            "Alert on symptoms with a runbook link; never on a metric nobody can act on.",
            "During an incident: declare severity, name a commander, post a timestamped update, stop "
            "guessing in public.",
            "Restore service first, understand second — then write the postmortem.",
            "File the follow-up actions with owners and dates; an action list without dates is a wish.",
        ],
        "gates": [
            "python3 -m unittest discover -s planner/tests -t .",
            "sh deploy/restore-drill.sh --help",
        ],
        "anti": [
            "Alerting on CPU while the login endpoint returns 500.",
            "A status page that goes down with the product.",
            "A postmortem that names a person instead of a mechanism.",
        ],
    },
    {
        "slug": "seo-aeo-and-structured-data",
        "title": "SEO, answer engines and structured data",
        "pack": "GROWTH",
        "areas": ["D9", "P12"],
        "master": "marketing-growth",
        "keywords": ["seo", "search", "schema", "structured data", "aeo", "content", "marketing"],
        "purpose": (
            "Make every page findable, quotable and citable: real URLs, honest markup, dates, canonical "
            "hosts, and machine-readable files that match what the page says."
        ),
        "when": [
            "Adding a page, a route or a data file.",
            "Changing titles, descriptions, structured data or robots policy.",
            "A crawler or an assistant quotes the site wrongly.",
        ],
        "context": [
            "`tools/prerender.py` writes one real document per view plus `llms.txt`, `llms-full.txt`, "
            "the sitemap, the Atom feed and robots; `render_page` owns the head.",
            "Structured data is per page: WebPage everywhere, WebSite + SearchAction on the home page, "
            "SoftwareSourceCode on a row, FAQPage on `/faq/`, DefinedTerm on an area.",
            "`site.config.json` → `baseUrl` is the switch for absolute canonicals, sitemap and feed; "
            "without it those files do not exist and `llms.txt` says so.",
        ],
        "procedure": [
            "Give every view its own path, title, description and canonical — no hash-only URLs.",
            "Write the answer in the first paragraph, then the evidence, then the date and the source.",
            "Declare only markup the visible page supports; invented ratings and hidden FAQs are spam.",
            "Keep `llms.txt` and `llms-full.txt` generated from the same data as the pages.",
            "Check internal links resolve to files that exist; a 404 in a crawl is a lost page.",
            "After deploy, submit the sitemap and inspect a row in Search Console.",
        ],
        "gates": [
            "python3 -m unittest discover -s app/tests -t .",
            "python3 tools/build_app.py --check",
        ],
        "anti": [
            "Canonical tags pointing at a domain you do not own.",
            "FAQ markup whose answers are not on the page.",
            "Indexing a search-results page and competing with the catalogue.",
        ],
    },
    {
        "slug": "growth-and-store-listing",
        "title": "Launch, store listing and distribution",
        "pack": "GROWTH",
        "areas": ["D7", "D8", "D9"],
        "master": "marketing-growth",
        "keywords": ["growth", "marketing", "launch", "aso", "store", "listing", "acquisition"],
        "purpose": (
            "Get the app in front of the people who need it: a listing that tells the truth, a launch "
            "that is prepared, and channels that do not require tracking users."
        ),
        "when": [
            "Preparing a Play Store or web launch.",
            "Writing listing copy, screenshots or the short description.",
            "A launch underperforms and nobody knows which channel did what.",
        ],
        "context": [
            "`store/listing/en-US/data-safety.md` holds the Data safety answers and the pre-upload "
            "checklist; they must match what the app actually does (no analytics, no accounts in the "
            "catalogue).",
            "The Android app must not link to web checkout for digital goods; the catalogue has no "
            "purchases at all.",
            "The repository already has the honest assets — counts, verification date, licence mix — "
            "use them instead of adjectives.",
        ],
        "procedure": [
            "Name the job the app does in the store's first line, using the words users search for.",
            "Screenshot the real app with real data; no mockups that promise a different product.",
            "Answer Data safety and content rating from the code, not from memory.",
            "Stage the launch: internal → closed → production, with a rollback plan.",
            "Prepare the announcement with one link and one claim you can prove.",
            "Measure with the store's own aggregate reports and server logs; resist adding a tracker.",
        ],
        "gates": [
            "python3 tools/build_app.py --check",
            "cd app && npm test",
        ],
        "anti": [
            "Keyword-stuffed listing copy that misdescribes the app.",
            "Data safety answers copied from another app.",
            "Prompting for a review before the user has done anything.",
        ],
    },
    {
        "slug": "support-and-documentation",
        "title": "Support operations and documentation",
        "pack": "SUPPORT",
        "areas": ["D11", "D12", "O2"],
        "master": "customer-support-writing",
        "keywords": ["support", "documentation", "docs", "help", "faq", "changelog", "writing"],
        "purpose": (
            "Answer the same question once, in the product, and make the written record good enough "
            "that support is an exception rather than a channel."
        ),
        "when": [
            "A question is asked twice.",
            "A release changes behaviour users can see.",
            "A policy, limit or error message changes.",
        ],
        "context": [
            "`/faq/` is generated with its `FAQPage` markup from one source, so an answer cannot drift "
            "from the page.",
            "Every README states what its surface will not do; that honesty is the support script.",
            "Emails are transactional only (`planner/product/mail.py`): verification, reset, invitation. "
            "There is no newsletter to unsubscribe from.",
        ],
        "procedure": [
            "Write the answer where the question is asked: inline help before a help centre.",
            "Use the user's words in the title, and the exact steps in the body.",
            "Say what happens next, who does it, and by when — or say that nobody will.",
            "Keep a changelog of user-visible changes with dates and links.",
            "Turn repeat tickets into a validation message, a label or a doc sentence.",
            "Log the decision, not the ticket: future readers need the reason.",
        ],
        "gates": [
            "python3 -m unittest discover -s app/tests -t .",
            "python3 tools/build_app.py --check",
        ],
        "anti": [
            "'Please clear your cache' as the first answer.",
            "A help page that describes a previous version.",
            "Support answers that promise a roadmap item nobody has committed to.",
        ],
    },
    {
        "slug": "ai-feature-engineering",
        "title": "AI features: prompting, evals and fallbacks",
        "pack": "AI",
        "areas": ["T13", "R7"],
        "master": "ai-ml-engineering",
        "keywords": ["ai", "llm", "rag", "prompt", "eval", "embedding", "openai", "model"],
        "purpose": (
            "Use a model where it adds judgement, keep a deterministic path when it fails, and measure "
            "quality instead of trusting a demo."
        ),
        "when": [
            "Adding a model call to the planner or the catalogue.",
            "Changing a prompt, a model or a context budget.",
            "A model output is wrong, slow, expensive or unavailable.",
        ],
        "context": [
            "`planner/ai.py` wraps the provider; with no key the product still works from the "
            "deterministic engine, and the UI says which source wrote each section.",
            "`planner/compose.py` merges model sections with framework text and records warnings per "
            "section; `planner/tests/test_ai.py` drives the failure modes.",
            "The catalogue ships no model at runtime: it is a static bundle, and adding one would break "
            "the offline and no-third-party promises.",
        ],
        "procedure": [
            "Decide what the model may decide and what must stay deterministic; write it down.",
            "Design the prompt with the context, the schema of the answer and one example of failure.",
            "Constrain the output (JSON schema or section tags) and validate before use.",
            "Budget: tokens, latency and cost per plan; degrade to framework text on timeout.",
            "Evaluate on a fixed set of ideas, comparing sections against the deterministic baseline.",
            "Record which sections came from the model, and let the user see it.",
        ],
        "gates": [
            "python3 -m unittest discover -s planner/tests -t .",
            "python3 -m unittest planner.tests.test_ai",
        ],
        "anti": [
            "A model call on the critical path with no fallback.",
            "Prompt changes with no evaluation, justified by 'it looks better'.",
            "Sending personal data to a provider without a documented basis.",
        ],
    },
    {
        "slug": "agent-skill-authoring",
        "title": "Authoring and harmonising agent skills",
        "pack": "AGENT",
        "areas": ["T11", "D12"],
        "master": "product-discovery",
        "keywords": ["agent", "skill", "claude", "prompt", "mcp", "tool", "workflow"],
        "purpose": (
            "Turn a discipline into a skill an agent can execute: a trigger, a procedure, the gates, "
            "the anti-patterns and the provenance — then harmonise many sources without copying their "
            "licences into a problem."
        ),
        "when": [
            "Adding or regenerating a skill under `skills/` or `skills/atlas/`.",
            "Merging several public skills into one.",
            "A skill reads well but an agent cannot follow it.",
        ],
        "context": [
            "Every master skill is frontmatter + when to use + procedure + practices + anti-patterns + "
            "verification, and its sources are vendored beside it with a provenance header.",
            "`tools/build_atlas.py` generates the app-specific atlas; `tools/build_plugin.py` packages "
            "the masters for installation; both are checked in CI with `--check`.",
            "Only MIT-licensed content is vendored; everything else is cited with a link and a licence "
            "note.",
        ],
        "procedure": [
            "Write the trigger first: when should an agent load this instead of improvising?",
            "Make the procedure executable: verbs, file paths, commands, and a check per step.",
            "Add the gates that prove the work, and the anti-patterns that waste a reviewer's time.",
            "Harmonise by deduplicating procedures, not by concatenating prose; keep the best "
            "checklist from each source.",
            "Record provenance: repo, path, commit, licence, and what was taken.",
            "Tailor last: replace generic advice with this repository's files, commands and invariants.",
        ],
        "gates": [
            "python3 tools/build_atlas.py --check",
            "python3 tools/build_plugin.py --check",
        ],
        "anti": [
            "A skill that restates a topic without a procedure.",
            "Vendoring unlicensed content 'for reference'.",
            "A skill that contradicts the repository's own test commands.",
        ],
    },
    {
        "slug": "localization-and-i18n",
        "title": "Localisation and internationalisation",
        "pack": "UX",
        "areas": ["P11"],
        "master": "ux-ui-design",
        "keywords": ["i18n", "l10n", "internationalization", "localization", "translation", "rtl"],
        "purpose": (
            "Ship an interface that survives translation: externalised strings, no concatenation, "
            "locale-aware dates and numbers, and a fallback that never renders a key."
        ),
        "when": [
            "Adding user-visible text to either surface.",
            "Adding a language or a locale-specific format.",
            "A translation shows a raw key, broken grammar or an overflowing label.",
        ],
        "context": [
            "The catalogue translates on the client with `app/i18n.js` (501 keys) and `app/lang.js`; "
            "the product is English only, deliberately.",
            "Content — repository names, descriptions, role and pack titles — is English by design and "
            "is not machine-translated; `docs/I18N.md` explains why.",
            "The HTML `lang` attribute follows the chosen language, and the prerendered pages are "
            "English because crawlers get one document per URL.",
        ],
        "procedure": [
            "Put every string in the dictionary with a key that describes intent, not the English words.",
            "Use placeholders with names (`{n}`), never string concatenation or plural guessing.",
            "Format dates, numbers and currency with `Intl`, not with hand-built strings.",
            "Leave room: assume +30% length in buttons, tabs and headings.",
            "Check the fallback: a missing key must show English, not `undefined` or the key.",
            "For right-to-left, mirror layout with logical properties, not per-component overrides.",
        ],
        "gates": [
            "cd app && npm test",
            "python3 -m unittest discover -s app/tests -t .",
        ],
        "anti": [
            "Translating content data (names, descriptions) with a machine and shipping it silently.",
            "Splitting a sentence around a link into two keys.",
            "Assuming English is the longest string.",
        ],
    },
    {
        "slug": "content-curation-and-verification",
        "title": "Catalogue curation and verification",
        "pack": "DATA",
        "areas": ["R8", "P10", "O6"],
        "master": "data-and-analytics",
        "keywords": ["catalog", "catalogue", "curation", "verification", "data quality", "dataset"],
        "purpose": (
            "Keep 267 rows true and dated: verify against the source, record what was checked and "
            "when, drop what cannot be verified, and make drift visible."
        ),
        "when": [
            "Adding, removing or reclassifying a row.",
            "Re-running verification before a release.",
            "A licence, archive state or link is wrong.",
        ],
        "context": [
            "`directory/verify.py` reads the GitHub API and rewrites `verification.csv`; `build.py` "
            "regenerates the catalogue, and `app/data/catalogue.json` is the app's copy.",
            "The build warns when the catalogue is more than 45 days old; the date is printed on every "
            "page.",
            "The audit in `directory/audit/` checks links, licences and the repository's own code "
            "patterns.",
        ],
        "procedure": [
            "Verify against the source, not against the last export.",
            "Record: licence, class, state, quality, date, and the URL that was checked.",
            "Treat a missing licence as `absent`, never as permissive.",
            "Re-check duplicates and pack membership when adding a row.",
            "Regenerate the catalogue, the app data and the plugin appendix in one change.",
            "Publish the date; if it is stale, say so rather than pretending.",
        ],
        "gates": [
            "cd directory && python3 -m unittest discover -s tests",
            "python3 tools/build_app.py --check",
            "python3 tools/build_plugin.py --check",
        ],
        "anti": [
            "Editing `app/data/catalogue.json` by hand — it is generated.",
            "Inferring a licence from the README.",
            "Keeping an archived row marked active because the page still loads.",
        ],
    },
    {
        "slug": "analytics-without-surveillance",
        "title": "Measurement without surveillance",
        "pack": "DATA",
        "areas": ["P12", "O4", "R2"],
        "master": "data-and-analytics",
        "keywords": ["analytics", "metrics", "kpi", "instrumentation", "tracking", "privacy"],
        "purpose": (
            "Know whether the app works without putting a tracker on the user: aggregate, server-side "
            "and minimal signals, and honest limits on what they can tell you."
        ),
        "when": [
            "Someone asks for analytics, a funnel or a conversion rate.",
            "Defining what success means for a release.",
            "Considering a third-party script 'just for measurement'.",
        ],
        "context": [
            "The catalogue has no analytics at all, and the CSP forbids third-party origins; users are "
            "told this in `/faq/` and the privacy policy.",
            "The planner has server-side events (`store.event`) for billing, sharing and account "
            "changes — the only behavioural record, and it is per-account.",
            "Store dashboards give installs and ratings in aggregate; the host gives request counts.",
        ],
        "procedure": [
            "Ask what decision the number changes; if none, do not collect it.",
            "Prefer server-side counts over client beacons: fewer parties, less leakage.",
            "Aggregate at write time where possible; keep individual records only where the user needs "
            "them (their own history).",
            "State the limits: no cohort analysis, no cross-device identity, no ad attribution.",
            "Document each metric's definition so two people cannot read it differently.",
            "Delete raw events on a schedule and say what the schedule is.",
        ],
        "gates": [
            "python3 -m unittest discover -s planner/tests -t .",
            "python3 -m unittest discover -s app/tests -t .",
        ],
        "anti": [
            "Adding GA4 'temporarily' — it breaks the CSP, the privacy page and the offline promise.",
            "A funnel that treats a page view as a user.",
            "Retention with no deletion date.",
        ],
    },
]

# Every atlas skill must reference a master skill that exists on disk.
MASTERS = {
    "product-discovery", "ux-ui-design", "accessibility", "frontend-engineering",
    "backend-and-apis", "data-and-analytics", "ai-ml-engineering", "security",
    "privacy-legal-compliance", "testing-qa", "devops-sre", "marketing-growth",
    "customer-support-writing",
}
