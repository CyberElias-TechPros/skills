# What is deployable, and what is not

Two different things live in this repository, and only one of them is a static site.

## The app — deployable to any static host

`app/www/` is the offline bundle: 267 dated repositories, 53 roles, 14 packs, the 72-area plan and the
capability audit, all client-side. It needs no server, no database and no key. `vercel.json` at the
repository root points a Vercel project at it:

```console
$ python3 tools/build_app.py            # regenerate app/www from the catalogue (already committed)
$ # on Vercel: import this repository, the settings in vercel.json are all that is needed
```

`tools/build_app.py --check` fails CI if `app/www` is stale, so what is deployed is what the tests
checked.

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
