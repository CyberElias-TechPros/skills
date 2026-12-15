# Privacy

Last updated: 2026-12-12. This page describes two things that share a repository but not a server:
the **offline app** (web, PWA and Android) and the **planner product** (the hosted service at
`planner.<domain>`). Where they differ, the heading says which one is meant.

## The short version

- **The offline app collects nothing and has no accounts.** In the default build it makes no network
  call at runtime. If a deployment turns advertising on (off by default), Google loads an ad only
  after the reader allows it — see *Advertising* below.
- **The planner product stores what it must to give you an account, a plan and a receipt**: your email,
  a password hash, the plans you write, and the minimal billing references Stripe gives us. No
  analytics, no advertising, no third-party scripts.
- **We do not sell data, and there is no data to sell from the app.**

## The offline app

### What it does

- **No network at runtime.** The catalogue, the plan, the roles and the audit all ship inside the
  bundle. A search is computed on the device. The only outbound links are ones a reader taps (GitHub,
  an issue form) and they open in the browser.
- **No accounts.** There is nothing to sign in to and no server to sign in to.
- **No analytics, no crash reporting, no third-party SDKs.** Advertising is off in the default build;
  where it is on, it is the only third-party request the app can make, and only after consent (see
  *Advertising*). The build sends a `Permissions-Policy` that disables geolocation, camera and
  microphone, and a Content-Security-Policy that allows the app's own origin — plus Google's ad
  origins only in a deployment that enables advertising.
- **No fonts, images or scripts from anyone else's server** — everything is generated and bundled.

### What is stored on your device

Saved rows, the compare list, plan statuses, the audit selection, the theme and the language live in
`localStorage` under the key `sd.v2`. They never leave the device. Clearing the app's storage — or the
browser's site data — deletes them, and the app cannot recover them.

### Advertising (only if a deployment enables it)

The default build contains no advertising: no ad script, no ad `ads.txt`, no third-party origin in its
policy. Where the operator enables Google AdSense, one labelled unit appears on catalogue **content
pages** — `/repo/…`, `/area/…`, `/role/…`, `/pack/…` — and never on search results, saved rows,
compare, the audit, legal pages, the 404, the planner product or the Android app (which removes the
unit before any request).

- **You choose first.** A notice asks before anything is requested from Google. "No ads" is a real
  refusal: no script, no request, no cookie. "Allow ads" loads Google's loader. The choice is stored
  on your device as `ai-skills-ads` and can be changed any time with **Ad settings** in the footer.
- **Google may set cookies** to cap frequency, measure ads and, where permitted, personalise them.
  How Google uses information from partner sites is at
  <https://policies.google.com/technologies/partner-sites>; you can opt out of personalised
  advertising at <https://adssettings.google.com> and <https://www.aboutads.info/choices/>.
  Non-personalised ads can still use cookies for frequency capping and fraud prevention.
- **We never receive your identity from Google**, and we do not sell data.
- **EEA, UK and Switzerland:** a Google-certified consent message must be configured in AdSense by the
  operator. The notice in this app is the app-side gate; it is not a substitute for that legal review.

Export (More → Export plan) writes one JSON file containing exactly those settings. It goes wherever
you put it. Import reads the same file. That is the whole backup and the whole sync story.

## The planner product

### What we store

- **Account**: email address, a PBKDF2-SHA256 password hash with a random salt, the date the account was
  created, whether the email has been verified, and your plan tier.
- **Plans and project content**: the idea you typed, the answers you gave, generated plan versions,
  comments, review and sign-off records (name, role, decision, note, email if you entered one), and the
  email addresses of teammates you invite.
- **Sessions**: a hash of the session token, plus the IP address and browser user-agent that created it.
  The raw token lives only in your `HttpOnly` cookie.
- **Activity**: an audit trail of events such as signup, login, plan generation and account deletion.
- **Usage counters**: how many plans you generated on a given day, so the free tier works.
- **Billing references**: the Stripe customer and subscription identifiers and the subscription status.
  **We never see or store card numbers**; Stripe's checkout collects them.

### Cookies

Exactly one cookie: the session cookie. It is `HttpOnly`, `SameSite=Lax`, and `Secure` over HTTPS. It
exists to keep you signed in. There are no advertising, analytics or preference cookies, so there is no
cookie banner to dismiss.

### Payments

Card payments are processed by Stripe. Stripe receives your payment details and the email address on
the checkout form, and returns a customer identifier to us. Stripe's own privacy policy governs what
Stripe does; our invoice records are kept because tax law requires it.

### How long we keep it

- Plan and account data: while the account exists, then deleted from the live database when you delete
  the account.
- Backups: encrypted copies rotate out within 30 days, so a deletion reaches them by then.
- Billing records: for as long as tax and accounting rules require, held by Stripe.
- Server logs: 14 days.

### Your rights

- **Export everything** you put in: `GET /api/account/export` returns one JSON file (the account page has
  the button).
- **Delete the account**: `DELETE /api/account` with your password. It deletes plans, shares, comments,
  sign-offs and sessions immediately.
- **Correct your email** or ask a question: write to the address below. If you are in Nigeria (NDPA
  2023), the EU or the UK (GDPR), the same rights apply: access, correction, deletion, portability,
  objection. We answer within 30 days.

### Where it is processed

The product runs on a single server in the region we deploy to; Stripe processes payments in its own
regions. If you need the current list of subprocessors for a data-processing agreement, ask and we will
send it.

### Security

Passwords are hashed with PBKDF2-SHA256 and a per-user salt; session tokens are stored hashed; the site
is HTTPS-only with a restricted Content-Security-Policy; the database is backed up and the backups are
tested by restoring them. No system is perfect; report a problem to the security address below and we
will tell you what we did about it.

## Children

The app and the product are intended for people old enough to enter a contract in their jurisdiction —
18 in Nigeria, 16 in most of the EU. They are not directed at children and we do not knowingly keep a
child's account.

## What the repository's tooling sees

The catalogue is refreshed by a GitHub Actions workflow that calls the public GitHub API for repository
metadata (licence, archived state, last push). That is a server-to-server call about public
repositories; it involves no reader of the app and no personal data.

## Changes to this page

If a change affects what is collected or why, the date at the top changes and the changelog says so. A
copy without a date is a copy that has quietly become wrong.

## Contact

- Privacy: [privacy@{{domain}}](mailto:privacy@{{domain}})
- Security: open a private advisory at
  https://github.com/CyberElias-TechPros/skills/security/advisories/new, or write to
  [security@{{domain}}](mailto:security@{{domain}}). Do not open a public issue for anything
  exploitable.
