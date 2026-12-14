# Operations

The one page to open when something is wrong, and the register of facts that only a human knows.
Replace every `‹…›` before launch; a placeholder in this file is an unfinished launch step.

The plan that produced this file is [`PRODUCTION-READINESS.md`](PRODUCTION-READINESS.md). This file is
the part that has to stay true after the plan is done.

## 1. The register

| Thing | Value | Where the credential lives | Renewal / review |
|---|---|---|---|
| Domain | `‹domain›` | ‹registrar› | auto-renew on; calendar 30 days before |
| DNS | Cloudflare (free) | ‹account email› + 2FA | — |
| Static host | ‹Vercel project `skills-directory` / Cloudflare Pages› | ‹account› | — |
| Planner host | `planner.‹domain›` | ‹provider› + SSH key | OS patches monthly |
| Mail (transactional) | ‹provider› | `PLANNER_SMTP_*` in `/etc/planner.env` | DMARC report monthly |
| Payments | Stripe (live) | `STRIPE_*` in `/etc/planner.env` | price/tax review quarterly |
| Play Console | `com.cyberelias.skills` | ‹account› + 2FA | target API annually |
| Upload keystore | `app/android/release.keystore` | ‹password manager› + offline copy | fingerprint: `‹SHA-256›` |
| Repo secrets | Vercel / Cloudflare / Android signing | GitHub → Settings → Secrets | access review quarterly |
| Backups | `‹b2:planner-backups›` | `‹rclone config›` | restore drill quarterly |
| Monitoring | `‹provider›` | ‹account› | alert test quarterly |

**Machine facts to record once:** planner version deployed, database schema version
(`PRAGMA user_version`), bundle build id (`app/data/version.txt`), and the date of the last successful
restore.

## 2. Deploy

### The static catalogue

```console
python3 tools/build_app.py --check          # must print "app bundle is current"
git push origin main                        # if the host builds from git
# or, with the workflow:
gh workflow run deploy.yml
```

Smoke test after every deploy (five URLs, one minute):

```console
for u in / /repo/gatling/gatling/ /packs/ /privacy/ /robots.txt; do
  printf '%s ' "$u"; curl -s -o /dev/null -w '%{http_code}\n' "https://‹domain›$u"
done
```

### The planner

```console
ssh planner@‹host›
cd /srv/planner && git fetch --tags && git checkout ‹tag›
.venv/bin/pip install --quiet .
sudo systemctl restart planner
systemctl status planner --no-pager
curl -fsS https://planner.‹domain›/api/health
```

**Before any deploy that touches `planner/product/db.py`: take a backup.** Migrations are forward-only;
rolling the code back does not roll the schema back.

## 3. Rollback

- **Static:** redeploy the previous tag (`git checkout ‹previous web tag›`, build, deploy). Verify the
  build id changed back.
- **Planner code:** `git checkout ‹previous tag›`, reinstall, restart. If the new release migrated the
  schema, roll forward with a fix instead — restoring the old code against a new schema is how data is
  lost.
- **Planner data:** restore (see §4) and accept the loss of everything after the backup.

## 4. Backups and restore

Nightly: [`deploy/planner-backup.sh`](../deploy/planner-backup.sh) → `.backup` → `integrity_check` →
gzip → offsite → 30-day rotation. **RPO 24 h, RTO 1 h.** If 24 h is too much, run it hourly; the file is
small.

Quarterly, and after any storage change:

```console
sudo sh deploy/restore-drill.sh
```

It restores into a scratch directory, checks integrity, prints row counts, and boots the product
against the copy. Record the date and the row counts in the register.

## 5. Environment (`/etc/planner.env`, mode 600, root-owned)

| Variable | Needed | Note |
|---|---|---|
| `PLANNER_ENV=production` | yes | refuses dev billing |
| `PLANNER_ALLOWED_ORIGINS` | if >1 host | comma-separated |
| `STRIPE_SECRET_KEY`, `STRIPE_PRICE_ID`, `STRIPE_WEBHOOK_SECRET` | for payments | live keys only here |
| `PLANNER_PRICE_AMOUNT`, `PLANNER_PRICE_CURRENCY` | if price ≠ $12 | must match Stripe |
| `PLANNER_SMTP_HOST`, `PLANNER_SMTP_PORT`, `PLANNER_SMTP_USER`, `PLANNER_SMTP_PASSWORD` | for reset mail | without it, reset links go to the outbox and are **not** delivered |
| `PLANNER_SMTP_TLS` | optional | `starttls` (default), `ssl`, `none` |
| `PLANNER_MAIL_FROM` | yes with SMTP | must be on a domain with SPF+DKIM |
| `PLANNER_MAIL_DIR` | optional | outbox for development; default `planner-data/outbox` |
| `PLANNER_AI_BASE_URL` + model list | optional | absent = framework drafts |
| `PLANNER_BACKUP_REMOTE`, `PLANNER_BACKUP_PING` | backup script | rclone remote, dead-man's switch |

Never set `PLANNER_ALLOW_DEV_BILLING` on a reachable server: with `PLANNER_ENV=production` it refuses
to boot, which is the correct behaviour.

**One process.** Rate limits live in memory (`planner/product/auth.py`), so two workers multiply every
limit and a restart forgets them. Do not add `--workers`.

## 6. Runbooks

### RB-1 — the catalogue is down

1. Is it one page or all of them? `curl -sI https://‹domain›/` and a row page.
2. Host status page; check DNS (`dig +short ‹domain›`).
3. Redeploy the last known-good tag. Verify with the five-URL loop.
4. If TLS expired: host dashboard → certificate; Caddy renews itself on the VPS route.
5. Post on the status page, then write the incident note.

### RB-2 — a catalogue row is wrong

1. Remove or correct the row in `directory/` (source of truth), not in `app/data`.
2. `cd directory && python3 build.py` (or the documented regenerate path), then
   `python3 -m router.sync_data`, `python3 tools/build_plugin.py`, `python3 tools/build_app.py`.
3. `python3 tools/build_app.py --check` and the suites; deploy.
4. `CHANGELOG.md`: what changed and why, with the date.

### RB-3 — the planner is down

```console
systemctl status planner --no-pager
journalctl -u planner -n 200 --no-pager
df -h /var/lib /var/log        # a full disk looks exactly like a crash loop
curl -s localhost:8080/api/health
```

Restart once. If it returns to a crash loop, take a backup if possible, then restore (§4) or roll back
the code. If the database is the cause, `sqlite3 … "PRAGMA integrity_check;"` tells you before you
choose.

### RB-4 — a payment did not grant Pro

1. Stripe dashboard → Developers → Events: was `checkout.session.completed` delivered? Resend it.
2. Does the event carry `client_reference_id` or `metadata.user_id`? If not, the checkout was created
   outside this app; fix by hand.
3. `SELECT tier, subscription_status, stripe_customer FROM users WHERE email = '…';`
4. Webhook returning 400 = signature secret mismatch; 500 = look in the journal. Re-sending is safe:
   `webhooks` table dedupes by event id.
5. Check the account's backlog: `SELECT * FROM events WHERE user_id = … ORDER BY id DESC LIMIT 20;`

### RB-5 — someone else is signed in to an account

The user opens **Account → Where you are signed in**: every device is listed with its address, the
sign-in time, the expiry, and a button that ends that one session. **Sign out everywhere else** keeps
the current device. If the password may be known, change it: that ends every other session too.

The same actions from a shell, where the id is the one the page shows (never a token):

```console
sqlite3 /var/lib/planner/planner.db "select created_at, expires_at, ip, agent from sessions \\
  join users on users.id = sessions.user_id where users.email = 'user@example.com'"
```

Prefer the page. The table holds token *hashes*; deleting a row by hand works, but the page also
records the event and clears the cookie.

### RB-6 — a secret leaked

1. Stripe: roll the key in the dashboard, update `/etc/planner.env`, restart, run a test-mode-style
   live smoke test (a real purchase and refund).
2. Session cookie: `DELETE FROM sessions;` (verify the table name first) — everyone signs in again.
3. Mail: rotate the SMTP password; check the provider's sent log for abuse.
4. GitHub/Play: revoke the token, re-issue, update the secret, re-run the workflow that uses it.
5. Look at the access log for what was done with it, and write the incident note.

### RB-7 — a Play release is rejected

1. Read the policy reason in Play Console → Policy status; it names the rule and the deadline.
2. Fix it, raise `versionCode`, rebuild, re-upload. Target API rejections are the common one: check
   `app/android/variables.gradle` against Google's current requirement.
3. Never argue in public; the console has an appeal route for genuine mistakes.

## 7. Monitoring matrix

| Surface | Check | Interval | Alert at |
|---|---|---|---|
| Catalogue | `https://‹domain›/repo/gatling/gatling/` contains `Apache-2.0` | 60 s | 2 failures |
| Sitemap | `https://‹domain›/sitemap.xml` 200, ≥ 400 `<loc>` | hourly | 1 failure |
| Planner | `https://planner.‹domain›/api/health` 200 | 60 s | 2 failures |
| TLS | days to expiry on both hosts | daily | < 14 days |
| Backup | dead-man's ping from the backup script | daily | silent 26 h |
| Disk | root and `/var/lib` usage | 15 min | > 80% |
| Payments | Stripe webhook success rate | daily | any 4xx/5xx burst |
| Android | crash rate / ANR in Play vitals | daily | any new cluster |

Two regions, one phone number, one inbox. Test both by stopping the planner for two minutes.

## 8. Cadence

| When | Do |
|---|---|
| Every deploy | `--check`, suites, five-URL smoke, one login, 24 h watch |
| Weekly | uptime + backups + cert days + Play vitals + top IPs and 5xx |
| Monthly | dependency audit (`pip-audit`, `npm audit`), OS patches, catalogue freshness, Stripe failed payments |
| Quarterly | catalogue re-verify PR, restore drill, axe/Lighthouse on live, access review, DMARC reports |
| Annually | domain, keystore register, Play target API, Stripe API version, privacy/terms review, licence audit |

## 9. Deadlines that bite

- **Play target API:** Android 16 (API 36) required for new apps and updates since 2026-08-31; the
  extension ended 2026-11-01. This tree targeted 34 until the upgrade; check
  `app/android/variables.gradle` before every release.
- **16 KB page sizes:** updates without support are blocked from 2027-02-01. Re-check after every
  Capacitor major (`zipalign -c -P 16 -v 4 <apk>`).
- **Catalogue date:** the claim is dated 2026-12-10 and the 45-day window closes 2027-01-24. The
  refresh workflow must run before then.
- **`security.txt` expiry:** the generated file carries `Expires: 2027-12-31`; bump it once a year
  in `tools/legal.py` so the file never claims to be current after it is not.
- **Domain and certificates:** auto-renew is not a backup; the calendar reminder is.
