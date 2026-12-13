# Every flow, audited: what was missing and what is left

The question behind this document was blunt: *does every user, doing every thing the product invites
them to do, reach the end of that action?* Not "does the code run" — does the **person** finish.

This is the register from that audit. It is written to be checked, not admired: every fixed item names
the symptom a user would have seen, the file that caused it, and the test that now fails if it comes
back. Everything that genuinely needs an owner, a browser, a device or a live account is in
[What is left](#what-is-left-and-why-it-is-not-in-this-repo), with the exact first step.

Method: route inventories read against the action maps in `planner/product/web/app.js` and
`app/app.js`; every `data-action` matched to a handler (including the object-literal methods a regex
misses); the server's route table read against what the pages call; error paths triggered on purpose;
and the whole thing re-run against the suites. An action with no handler, or a route with no caller, is
a gap even when nothing crashes.

---

## The journeys, and where they now end

| Who | What they try to do | Ends at |
|---|---|---|
| A stranger | Land on `/`, understand it in ten seconds, search, open a repository | A dated row with a working link, offline-capable |
| A stranger | Path-link a repository (`/repo/…`, `/packs/…`, `/plan/`) and share the URL | The same page, server-rendered, with a canonical URL |
| A stranger | Type a URL that does not exist | `404.html` with a route home and links to the four main sections |
| A reader | Install the PWA, go offline, reopen, read a policy | Catalogue **and** the five policy pages from the service-worker cache |
| A reader | Export/import their saved plan, compare, run an audit | A file they can keep, or a pasted JSON that restores |
| An Android user | Export the catalogue from the installed app | A sheet with the JSON and Copy, because the WebView never fires a download |
| An Android user | Press the hardware back button | The previous view (verified by code path; see device note below) |
| A planner visitor | Type an idea, hit the sign-up wall, create an account | The same idea already in the composer |
| An invited teammate | Open `/#/p/<id>` from an email while signed out | Sign-in, then **that project** — the destination is no longer lost |
| A planner user | Generate a plan; generation fails | The error, a **Try again** button, and a Generate button that works |
| A planner user | Buy Pro on the web, come back | `?billing=success` toasted, URL cleaned, plan shown as Pro |
| A planner user | Confirm an email address from the mail link | `?verified=1` toasted, `/api/me` refetched, address shown as confirmed |
| A planner user | Change a mistyped email | Password proof, new address, verification mail, account marked unconfirmed |
| A planner user | Change a password | Current-password proof, other sessions signed out, this one kept |
| A planner owner | Invite a teammate to comment | A row **and** a mail to that address (honest toast if no SMTP) |
| A planner owner | Look at, close or revoke a share link | A table of links with state and a Revoke button |
| A subscriber | Get refunded or lose a chargeback | Back to free, status `refunded`/`disputed` |
| A subscriber | Have a failed card succeed on retry | Back to Pro without a support ticket |
| An operator | `curl -I` or an uptime monitor hits either server | `200` with headers and no body, not `501` |
| A screen-reader user | Move between planner views | Focus moves to the new heading |

---

## Fixed in this pass

Each line is a real defect that was in the working tree before this audit, not a hypothetical.

**Accounts (`planner/product/server.py`, `planner/product/db.py`)**

1. **The policy promised an email change that did not exist.** `mail.reset_message` and `/account`
   told people to fix a wrong address there; no endpoint and no UI did. Added
   `POST /api/account/email` (`change_email`): password proof, `auth.validate_email`, `409` if another
   account holds the address, re-sends verification, `changed:false` when it is a no-op.
   *Proof:* `planner/tests/test_recovery.py::AccountChanges` (wrong password → 403, invalid → 400,
   old address stops logging in, new one does, account unconfirmed again, duplicate address → 409).
2. **No password change at all.** Added `POST /api/account/password` (`change_password`): current
   password, refuses reuse, `store.set_password`, `account.password` event, and a fresh session cookie
   so the page the user is on stays signed in while every other session dies. *Proof:* same class
   (403 on bad current password, second cookie dead, new one alive, new password logs in, reuse → 400).
3. **The account page had no such sections.** Added "Change the email" and "Change the password",
   with `change-email` / `change-password` handlers, `autocomplete` hints and a password note.

**Sign-in and the way back (`planner/product/web/app.js`)**

4. **A 401 mid-session left a blank page and a header that still said "signed in".** `api()` now
   clears `state.user`, toasts "Your session ended…", and sends the browser to `#/signin`.
5. **`?verified=1` and `?billing=success` were dead parameters.** The server redirected to them; the
   page never read them, so nothing was confirmed out loud and the parameter stayed in the URL.
   `handleReturnParams()` toasts, strips the parameter with `replaceState`, and refetches `/api/me`.
6. **A project link hit the sign-in wall and forgot where it was going.** `goSignIn()` stores the
   in-app hash in `sessionStorage`; `takeReturnTo()` accepts only an in-app route, uses it once. The
   invited-teammate journey now ends in the project. *Proof:* five checks in
   `app/tests/planner-product-ui.test.mjs` (sent to sign in, destination kept, plan opens after sign-up,
   the right plan is on screen, destination consumed).
7. **Signing up never said a confirmation mail was sent.** The response's `verification_sent` was
   ignored; the toast now says whether it went out or must be resent from Account.
8. **A failed generation left the Generate button disabled** and a raw error string. The job error now
   renders a **Try again** button and re-enables Generate.
9. **`openVersion` could reject uncaught** (deleted version, lost access), blanking the view. It now
   toasts and returns to the project.
10. **No focus move between views.** `focusHeading()` focuses the new `h1`/`h2` after a route change.

**Invitations (`planner/product/{mail,server}.py`, UI)**

11. **An invitation was a row in a table and nothing else.** The teammate was never told; the owner's
    toast ("They need an account with that address") assumed a mail that did not exist. Added
    `mail.invite_message(owner, project, role, url)`, sent from `add_member`, with the result returned
    as `invite: {sent, mode}` so the UI can say exactly one of three true things: emailed, saved with
    no SMTP configured, or saved but not sent. *Proof:* `test_recovery.py` asserts the outbox holds the
    invitation, the link `/#/p/<id>`, and the role wording.

**Billing (`planner/product/billing.py`)**

12. **Refunds and lost chargebacks kept Pro.** `apply_event` handled checkout, subscription and
    payment-failed only. Added `charge.refunded`, `charge.dispute.created`, `charge.dispute.closed`
    (lost only) → free with `refunded`/`disputed`, and `invoice.payment_succeeded` → a `past_due`
    account is reinstated. *Proof:* two tests in `planner/tests/test_product.py::Billing`.

**Transport (`planner/product/transport.py`, `planner/web/server.py`)**

13. **`HEAD` was a 501 on both servers.** Uptime monitors and `curl -I` use it. Added `do_HEAD` and
    suppressed the body while keeping `Content-Length`. *Proof:*
    `test_recovery.py::Headers` and `test_web.py::WebServer` (status, `Content-Type`, empty body).

**Static catalogue (`app/`, `tools/`)**

14. **Android export silently did nothing.** The `download` attribute is ignored in a WebView. Export
    now opens a sheet with the JSON and a **Copy** button (`showExportSheet`, `copy-export`,
    `close-export`). *Proof:* four checks in `app/tests/ui.test.mjs`.
15. **A path-routed row showed a stale "updated" stamp.** `loadVersion()` read `parseHash()`; it now
    uses the active route, so `/repo/…` and `#/…` agree.
16. **Unknown URLs on the static host had no page.** `tools/prerender.py::not_found` (noindex, links to
    `/`, `/packs/`, `/roles/`, `/plan/`), written as `www/404.html` by `tools/build_app.py`.
    *Proof:* `test_prerender.py` (page count, the 404 test, noindex/JSON-LD exemptions).
17. **The five policy pages were not offline.** The service worker cached the shell only, so an
    offline reader got the app instead of the policy. `/privacy/`, `/terms/`, `/refunds/`,
    `/accessibility/`, `/licences/` are now precached.
18. **The reset and verification pages used classes that did not exist** (server-rendered, outside the
    SPA). Added `.auth-page`, `.card.narrow`, `.notice` to `planner/product/web/styles.css`.

**Native sharing (`app/app.js`, `tools/{prerender,build_app}.py`)**

20. **"Copy link" inside the installed app copied `https://localhost/…`.** A WebView has no address
    bar, so the one action built for sharing produced a link nobody else can open. The build now bakes
    the public origin into the shell (`prerender.site_origin`, only when `site.config.json.baseUrl` is
    set), and `copy-link` shares `origin + route` in the app, refuses honestly when no origin is
    configured, and still copies `location.href` on the web. *Proof:* two checks in
    `app/tests/ui.test.mjs` and `test_prerender.py::…origin_is_baked_in…`.

**Docs**

19. **README's APK link was `../../releases/latest`** — outside the repository, a 404 on GitHub. Now
    the absolute releases URL.

---

## Deliberate limits, named so nobody re-discovers them as bugs

- **Rate limits are per process** (`planner/product/auth.py:RateLimiter`, in memory). One process is
  the supported deployment; a second worker multiplies every limit. The fix is a shared counter, not a
  code change to the limiter.
- **No CSRF token.** Sessions are `SameSite=Lax` and state-changing requests are checked against the
  request origin; documented rather than papered over.
- **The planner product is English only.** The catalogue's i18n is for the catalogue.
- **Sign-off requests do not email the reviewer.** No address is captured when a link is made; the
  owner copies the link. Adding a "send to" field would be a feature, and a new place to leak an
  address — deliberately out of scope.
- **A won dispute leaves the account on free** until the next subscription event. Downgrading on a
  dispute that is later won is the safer failure; the reverse charges for a plan nobody approved.
- **Legal mailboxes are placeholders** (`privacy@your-domain.example`) until the domain owner sets
  real ones; the pages say so.
- **The playground (`planner/web/server.py`) has no accounts**, therefore no rate limiting or
  revocation. It is a local tool; the product is the deployed surface.

## What is left, and why it is not in this repo

These cannot be closed by a commit. Each has a first step that takes minutes.

| Gap | Why it needs a person | First step |
|---|---|---|
| Canonical host, sitemap URLs, OG URLs, the share link inside the app | Needs the real domain | Put it in `site.config.json` → `baseUrl`, run `python3 tools/build_app.py`, deploy |
| Verification, reset and invitation mail reaching a real inbox | Needs SMTP credentials | Set `PLANNER_SMTP_HOST/PORT/USER/PASSWORD/FROM` in the host's secret store, send one mail to yourself |
| Live payments, refunds, chargebacks | Needs a live Stripe account and webhook secret | Stripe dashboard → webhook endpoint `/api/billing/webhook`, paste the signing secret, run a test-mode refund first |
| Android back button, share sheet, install prompt, offline deep link | Needs the device/WebView | `npx cap run android` on a real phone; press back from a row, export, install to home screen, then airplane mode |
| Production Play listing | Needs Play Console, a keystore, and 12 testers for 14 days on a personal account | `docs/APK-RELEASE.md`, step by step |
| A real restore drill | Needs the host and a backup file | `deploy/restore-drill.sh` against a copy of the database |
| Search Console, Lighthouse, screen-reader pass | Needs a browser and a real URL | `docs/SEO.md` and `lighthouserc.json`; then one NVDA/VoiceOver pass over the planner |
| A second app server | Needs a shared rate-limit store first | Pick Redis or a SQLite/Postgres table, then change `RateLimiter` |

## Re-running the proof

```bash
python3 -m unittest discover -s planner/tests -t .   # 266 OK
python3 -m unittest discover -s app/tests -t .       # 39 OK
cd directory && python3 -m unittest discover -s tests # 17 OK
cd app && npm test                                   # 127 catalogue checks + product UI
python3 tools/build_app.py --check                    # 463 files, current
PATH=/tmp/lint/bin:$PATH ./bin/lint                   # ruff + mypy clean
```

If one of the journeys above stops ending where the table says it ends, one of those commands is the
place it shows up first.
