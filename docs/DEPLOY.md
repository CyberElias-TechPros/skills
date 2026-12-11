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
