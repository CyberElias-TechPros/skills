---
name: seo-aeo-and-structured-data
description: Make every page findable, quotable and citable: real URLs, honest markup, dates, canonical hosts, and machine-readable files that match what the page says. Use when working on GROWTH-20 concerns in the Skills Directory repository; 12 verified sources, this app's gates and its anti-patterns.
license: CC-BY-4.0
version: "1.0.0"
metadata:
  pack: GROWTH-20
  areas: D9, P12
  domain-master: skills/marketing-growth/SKILL.md
---

# SEO, answer engines and structured data

Make every page findable, quotable and citable: real URLs, honest markup, dates, canonical hosts, and machine-readable files that match what the page says.

## When to use this

- Adding a page, a route or a data file.
- Changing titles, descriptions, structured data or robots policy.
- A crawler or an assistant quotes the site wrongly.

## What this app already does

- `tools/prerender.py` writes one real document per view plus `llms.txt`, `llms-full.txt`, the sitemap, the Atom feed and robots; `render_page` owns the head.
- Structured data is per page: WebPage everywhere, WebSite + SearchAction on the home page, SoftwareSourceCode on a row, FAQPage on `/faq/`, DefinedTerm on an area.
- `site.config.json` → `baseUrl` is the switch for absolute canonicals, sitemap and feed; without it those files do not exist and `llms.txt` says so.

## Procedure

1. Give every view its own path, title, description and canonical — no hash-only URLs.
2. Write the answer in the first paragraph, then the evidence, then the date and the source.
3. Declare only markup the visible page supports; invented ratings and hidden FAQs are spam.
4. Keep `llms.txt` and `llms-full.txt` generated from the same data as the pages.
5. Check internal links resolve to files that exist; a 404 in a crawl is a lost page.
6. After deploy, submit the sitemap and inspect a row in Search Console.

## Gates — none of these may fail

```console
python3 -m unittest discover -s app/tests -t .
python3 tools/build_app.py --check
```

## Anti-patterns in this app

- Canonical tags pointing at a domain you do not own.
- FAQ markup whose answers are not on the page.
- Indexing a search-results page and competing with the catalogue.

## Sources — 12 verified repositories

| Repository | Licence | State | Verified | What it is |
|---|---|---|---|---|
| [`coreyhaines31/marketingskills`](https://github.com/coreyhaines31/marketingskills) | MIT (permissive) | active | 2026-12-10 | Marketing skills for Claude Code and AI agents. CRO, copywriting, SEO, analytics, and growth engineering. |
| [`towfiqi/serpbear`](https://github.com/towfiqi/serpbear) | MIT (permissive) | active | 2026-12-10 | Search Engine Position Rank Tracking App |
| [`boraoztunc/skills`](https://github.com/boraoztunc/skills) | MIT (permissive) | active | 2026-12-10 | Claude Code skills for copywriting, SEO, design, and more |
| [`TryGhost/Ghost`](https://github.com/TryGhost/Ghost) | MIT (permissive) | active | 2026-12-10 | Independent technology for modern publishing, memberships, subscriptions and newsletters. |
| [`plausible/analytics`](https://github.com/plausible/analytics) | AGPL-3.0 (strong) | active | 2026-12-10 | Open source, privacy-first web analytics. Lightweight, cookie-free Google Analytics alternative. Self-hosted… |
| [`knadh/listmonk`](https://github.com/knadh/listmonk) | AGPL-3.0 (strong) | active | 2026-12-10 | High performance, self-hosted, newsletter and mailing list manager with a modern dashboard. Single binary app. |
| [`matomo-org/matomo`](https://github.com/matomo-org/matomo) | GPL-3.0 (strong) | active | 2026-12-10 | Empowering People Ethically 🚀 — Matomo is hiring! Join us → https://matomo.org/jobs Matomo is the leading… |
| [`n8n-io/n8n`](https://github.com/n8n-io/n8n) | NOASSERTION (unclear) | active | 2026-12-10 | Fair-code workflow automation platform with native AI capabilities. Combine visual building with custom code,… |
| [`umami-software/umami`](https://github.com/umami-software/umami) | MIT (permissive) | active | 2026-12-10 | Umami is a privacy-first web and product analytics platform. Traffic, campaigns, behavior, conversions, and… |
| [`electerious/Ackee`](https://github.com/electerious/Ackee) | MIT (permissive) | active | 2026-12-10 | Self-hosted, Node.js based analytics tool for those who care about privacy. |
| [`dubinc/dub`](https://github.com/dubinc/dub) | NOASSERTION (unclear) | active | 2026-12-10 | The modern link attribution platform. Loved by world-class engineering teams at Twilio, Zillow, Jobber,… |
| [`pentacent/keila`](https://github.com/pentacent/keila) | AGPL-3.0 (strong) | active | 2026-12-10 | Open Source Newsletter Tool. |

These are catalogue rows verified on 2026-12-10; the licence shown is what GitHub reports. Read a licence before copying code, and prefer the repository's own documentation over any summary. The generic method for this discipline is [`skills/marketing-growth/SKILL.md`](../../marketing-growth/SKILL.md); this file is the app-specific procedure derived from it and from these sources.

---

Generated by `tools/build_atlas.py` from `tools/atlas_source.py` and `app/data/catalogue.json`. Do not edit by hand.
