# What is deployable, and what is not

Two different things live in this repository, and only one of them is a static site.

## The app — deployable to any static host

The app is the offline bundle in `app/www/`: 267 dated repositories, 53 roles, 14 packs, the 72-area
plan and the capability audit, all client-side. No server, no database, no key, no network call at
runtime.

Where the folders are, because this is where people get lost:

| Path | What it is | In git? |
|---|---|---|
| `app/` | the sources: `index.html`, `styles.css`, `app.js`, `core.js`, `lang.js`, `sw.js`, `manifest.webmanifest`, plus the generated `data/catalogue.json` and `icons/` | yes |
| `app/www/` | **the deployable bundle** — those files in one directory, 13 files, ~325 KB | no, it is a build directory (`.gitignore`) |
| `tools/build_app.py` | builds `app/www/` from `app/` and the CSVs; `--check` fails CI if it is stale | yes |
| `tools/vercel_build.sh` | what Vercel runs: picks `python3`, builds the bundle, fails if `app/www/index.html` is missing | yes |
| `vercel.json` | repository root: output `app/www`, build `sh tools/vercel_build.sh`, no framework, no install, `sw.js` uncached, CSP + `Permissions-Policy` + `X-Frame-Options` on everything | yes |
| `app/android/` | the Capacitor project (the APK), not part of a web deploy | yes |
| `planner/product/web/` | the *product's* pages, served by `python3 -m planner serve` — not a static site | yes |

Because `app/www/` is not committed, a host that only serves files cannot deploy it as-is: it has to
build it.

Cache policy is decided once: `vercel.json` carries it, the build renders it into `app/www/_headers`
for Cloudflare Pages and Netlify, and `app/tests/test_headers.py` fails if the asset stamping and the
`immutable` headers ever disagree. [`CLOUDFLARE.md`](CLOUDFLARE.md) has the arithmetic and the
host-by-host comparison. `vercel.json` therefore carries a `buildCommand`, and a fresh checkout is enough.

### Before any host: set the origin

`site.config.json` holds the one thing the build cannot know — the public URL:

```console
$ cat site.config.json
{"baseUrl": ""}
$ echo '{"baseUrl": "https://skills.example.com"}' > site.config.json
$ python3 tools/build_app.py          # 423 pages, sitemap.xml, feed.xml, llms.txt, absolute canonicals
```

Leave it empty and canonicals stay relative, no sitemap is written, and `security.txt` is skipped (its
`Contact` needs a real domain); nothing breaks, but you are leaving `docs/SEO.md`'s work half-done and
a store reviewer without a policy URL.

On Vercel you can skip this step: the build reads `VERCEL_PROJECT_PRODUCTION_URL` and uses
`https://<that host>` when `baseUrl` is empty. So `https://ai-skills.vercel.app/sitemap.xml` and
absolute canonicals appear by default, and a custom domain later only needs `baseUrl` filled in (or a
project rename) to take over. `baseUrl` always wins when it is set, and a preview deployment keeps
relative URLs unless the variable resolves to a production host.

The build also writes the five trust pages — `/privacy/`, `/terms/`, `/refunds/`, `/accessibility/`,
`/licences/` — from `docs/legal/`. They are ordinary documents in the bundle, cached and linked like
the rest, and `app/tests/test_prerender.py` fails if one goes missing or loses its canonical.

### Vercel, from the dashboard

1. **vercel.com/new** → import `CyberElias-TechPros/skills`.
2. Framework Preset: **Other**. Root Directory: **leave as the repository root** (the default).
3. Build Command: **`sh tools/vercel_build.sh`** · Output Directory: **`app/www`** · Install Command:
   **empty** (override it, do not run `npm install`).
4. Environment variables: none. Deploy.

Steps 2–4 are already in `vercel.json`, so the import should show them filled in; if the dashboard
offers an Output Directory of its own, clear it so `vercel.json` wins. The build takes about a second.

What you get: 466 files, of which 423 are HTML pages (`/repo/…`, `/pack/…`, `/role/…`, `/area/…` and
the lists), plus `sitemap.xml`, `robots.txt`, `_headers` and, once `baseUrl` is set, `/.well-known/security.txt`. Vercel serves `/repo/gatling/gatling/`
from that directory automatically; `vercel.json` sends `no-cache` for every directory page and a
year-long immutable cache for the stamped assets.

### Vercel, from a terminal

```console
$ npx vercel deploy --prod          # reads vercel.json, builds, publishes
```

No repository link required — the CLI uploads `.vercelignore`d sources, runs the build command in
Vercel's image and publishes `app/www`. To skip the remote build entirely, publish the folder:

```console
$ sh tools/vercel_build.sh
$ npx vercel deploy app/www --prod  # a plain static upload of the 13 files
```

### Hands-off deploys

`.github/workflows/deploy.yml` publishes on every push to `main` once three repository secrets
exist, and does nothing (with a notice, not a failure) until then:

| Secret | Where it comes from |
|---|---|
| `VERCEL_TOKEN` | vercel.com/account/tokens → Create Token |
| `VERCEL_ORG_ID` | `npx vercel link` writes `.vercel/project.json`; `orgId` is the value |
| `VERCEL_PROJECT_ID` | the same file, `projectId` |

The job builds with `sh tools/vercel_build.sh` and then uploads the finished `app/www` folder
(`npx vercel deploy app/www --prod`), so Vercel never has to build anything: what ships is exactly
the 13 files `--check` verified. If the upload path is refused by the account ("project settings"
errors — this was tried), the dashboard route above is unchanged and works: connecting the
repository in the Vercel UI makes Vercel build `vercel.json` itself on every push, with no secrets
and no workflow.

### Any other static host

```console
$ sh tools/vercel_build.sh          # or: python3 tools/build_app.py
$ # serve app/www/ from the host root; index.html is the entry point
$ python3 -m http.server 8080 --directory app/www
```

`tools/build_app.py --check` fails CI if `app/www` is stale, so what is deployed is what the tests
checked. The bundle has no external request — no font, no CDN, no analytics — so it behaves the same
behind a captive portal as it does on fibre.

### When the host asks for a Dockerfile

Some hosts do not take a build command at all: they look for a `Dockerfile`, or for a runtime they
recognise (`package.json`, `requirements.txt`, a `Procfile`), and when they find none they say so and
stop:

> Could not find a Dockerfile, nor detect a runtime or framework from source code.
> Error: Could not detect runtime or Dockerfile

That is not a bug in the repository. There is no root `package.json` because nothing here is built by
Node, and the site is generated by a Python script into a directory that `.gitignore` keeps out of
git. The repository therefore ships the one file those hosts want:

```console
$ docker build -t ai-skills .
$ docker run --rm -p 8080:8080 ai-skills     # http://localhost:8080
```

The image is two stages: `python:3.13-slim` runs `sh tools/vercel_build.sh` — the same script Vercel
runs — and `caddy:2-alpine` serves the finished `app/www` on `{$PORT:8080}`. Nothing is copied from a
developer's machine; if the build fails, the image fails, because an empty catalogue looks like a bug
in the catalogue. Headers and caching are the ones `vercel.json` declares, and
`app/tests/test_container_config.py` fails if the two copies drift.

| Host | What to set |
|---|---|
| Fly | `fly launch --no-deploy` (it finds the Dockerfile now), `internal_port = 8080` in `fly.toml`, `fly deploy` |
| Render | New Web Service → Docker → Dockerfile at the repository root; no build or start command |
| Railway | Deploy from the repo; it uses the Dockerfile and the exposed port |
| Cloud Run | `gcloud run deploy ai-skills --source . --port 8080 --allow-unauthenticated` |

Static hosting is still the cheaper answer for this half of the product, and the headers are the same
either way. What the image buys you is a host that also runs the planner: add `python3 -m planner
serve` as a second process and one box serves both surfaces.

The image build is not exercised by this repository's CI — the runner has no Docker daemon — so treat
the first `docker build` as the test of it that it is.

## The atlas page — the smallest thing that can go live

`site/` is one page: the 50 skills and their strongest repositories, verified against the GitHub API.
It is generated from `planner/data/ai-skills.csv` by `tools/build_site.py`, it embeds its data (no
fetch, no CDN, no font host), and it makes no claim a CSV could contradict — `planner/tests/test_site.py`
compares the page against the catalogue and fails if either drifts.

```console
$ python3 tools/build_site.py           # write site/
$ python3 tools/build_site.py --check   # what CI runs
$ npx vercel deploy site --prod         # if you would rather not link the repository
```

It exists for the case where the repository cannot be linked to the host: three text files can be
uploaded by hand, while the offline app (`app/www`, with its PNG icons) is better served from git.
Publish one or the other, not both on the same domain — `vercel.json` deploys `app/www`.

### What this repository's automation could not do

On 2026-12-10 the connected Vercel account had no GitHub login connection, so `create_project` with a
git source was refused; a deployment from the same source then failed because Vercel's GitHub API quota
was exhausted, and the files-upload path was refused for want of `projectSettings`. The project
`skills-directory` exists and is empty. Linking GitHub in Vercel — or running the command above from a
machine where `vercel` is logged in — finishes it; nothing in this repository needs to change.

## Linking the two deployments into one product

The catalogue and the planner are separate deploys on purpose (see `docs/DESIGN.md`), but they read
as one product when each knows where the other lives:

```console
# site.config.json, before building the catalogue
{"baseUrl": "https://catalogue.example", "plannerUrl": "https://planner.example"}

# /etc/planner.env, on the planner host
PLANNER_CATALOGUE_URL=https://catalogue.example
```

With `plannerUrl` set, the catalogue's navigation and footer link to the planner. With
`PLANNER_CATALOGUE_URL` set, the planner's header links to the catalogue and its Catalogue and Trust
footer columns point at the real pages. Neither is guessed: unset means no link, and the footer falls
back to the source repository.

## The product — a process, not a static site

`python3 -m planner serve` is a Python HTTP server with a SQLite file, Stripe webhooks and a job
queue. Vercel's functions are not a home for it: no persistent filesystem, no long-lived process, and
a 10-second default timeout. It runs on any host that gives you a process and a disk (a VPS, Fly,
Render, Railway, a container):

```console
$ PLANNER_ENV=production python3 -m planner serve --port 8080 --db /data/planner.db
```

What that needs, plainly:

| Concern | What to do |
|---|---|
| Persistence | Put the SQLite file on a mounted volume; back it up like a database |
| TLS | Terminate at the proxy and send `X-Forwarded-Proto: https` so cookies are `Secure` |
| Origins | Set `PLANNER_ALLOWED_ORIGINS` to your hostname if you run more than one |
| Payments | `STRIPE_SECRET_KEY`, `STRIPE_PRICE_ID`, `STRIPE_WEBHOOK_SECRET`; leave `PLANNER_ALLOW_DEV_BILLING` unset |
| Scale | One process is the supported deployment: rate limits are in memory (see `docs/README.md`) |
| Health | `GET /api/health` returns the version and the build stamp |

Nothing here does that for you, and this file will not pretend otherwise.
