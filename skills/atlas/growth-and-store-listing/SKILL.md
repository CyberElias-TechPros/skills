---
name: growth-and-store-listing
description: Get the app in front of the people who need it: a listing that tells the truth, a launch that is prepared, and channels that do not require tracking users. Use when working on GROWTH-20 concerns in the Skills Directory repository; 12 verified sources, this app's gates and its anti-patterns.
license: CC-BY-4.0
version: "1.0.0"
metadata:
  pack: GROWTH-20
  areas: D7, D8, D9
  domain-master: skills/marketing-growth/SKILL.md
---

# Launch, store listing and distribution

Get the app in front of the people who need it: a listing that tells the truth, a launch that is prepared, and channels that do not require tracking users.

## When to use this

- Preparing a Play Store or web launch.
- Writing listing copy, screenshots or the short description.
- A launch underperforms and nobody knows which channel did what.

## What this app already does

- `store/listing/en-US/data-safety.md` holds the Data safety answers and the pre-upload checklist; they must match what the app actually does (no analytics, no accounts in the catalogue).
- The Android app must not link to web checkout for digital goods; the catalogue has no purchases at all.
- The repository already has the honest assets — counts, verification date, licence mix — use them instead of adjectives.

## Procedure

1. Name the job the app does in the store's first line, using the words users search for.
2. Screenshot the real app with real data; no mockups that promise a different product.
3. Answer Data safety and content rating from the code, not from memory.
4. Stage the launch: internal → closed → production, with a rollback plan.
5. Prepare the announcement with one link and one claim you can prove.
6. Measure with the store's own aggregate reports and server logs; resist adding a tracker.

## Gates — none of these may fail

```console
python3 tools/build_app.py --check
cd app && npm test
```

## Anti-patterns in this app

- Keyword-stuffed listing copy that misdescribes the app.
- Data safety answers copied from another app.
- Prompting for a review before the user has done anything.

## Sources — 12 verified repositories

| Repository | Licence | State | Verified | What it is |
|---|---|---|---|---|
| [`TryGhost/Ghost`](https://github.com/TryGhost/Ghost) | MIT (permissive) | active | 2026-12-10 | Independent technology for modern publishing, memberships, subscriptions and newsletters. |
| [`coreyhaines31/marketingskills`](https://github.com/coreyhaines31/marketingskills) | MIT (permissive) | active | 2026-12-10 | Marketing skills for Claude Code and AI agents. CRO, copywriting, SEO, analytics, and growth engineering. |
| [`plausible/analytics`](https://github.com/plausible/analytics) | AGPL-3.0 (strong) | active | 2026-12-10 | Open source, privacy-first web analytics. Lightweight, cookie-free Google Analytics alternative. Self-hosted… |
| [`knadh/listmonk`](https://github.com/knadh/listmonk) | AGPL-3.0 (strong) | active | 2026-12-10 | High performance, self-hosted, newsletter and mailing list manager with a modern dashboard. Single binary app. |
| [`matomo-org/matomo`](https://github.com/matomo-org/matomo) | GPL-3.0 (strong) | active | 2026-12-10 | Empowering People Ethically 🚀 — Matomo is hiring! Join us → https://matomo.org/jobs Matomo is the leading… |
| [`n8n-io/n8n`](https://github.com/n8n-io/n8n) | NOASSERTION (unclear) | active | 2026-12-10 | Fair-code workflow automation platform with native AI capabilities. Combine visual building with custom code,… |
| [`umami-software/umami`](https://github.com/umami-software/umami) | MIT (permissive) | active | 2026-12-10 | Umami is a privacy-first web and product analytics platform. Traffic, campaigns, behavior, conversions, and… |
| [`electerious/Ackee`](https://github.com/electerious/Ackee) | MIT (permissive) | active | 2026-12-10 | Self-hosted, Node.js based analytics tool for those who care about privacy. |
| [`dubinc/dub`](https://github.com/dubinc/dub) | NOASSERTION (unclear) | active | 2026-12-10 | The modern link attribution platform. Loved by world-class engineering teams at Twilio, Zillow, Jobber,… |
| [`pentacent/keila`](https://github.com/pentacent/keila) | AGPL-3.0 (strong) | active | 2026-12-10 | Open Source Newsletter Tool. |
| [`mautic/mautic`](https://github.com/mautic/mautic) | NOASSERTION (unclear) | active | 2026-12-10 | Mautic: Open Source Marketing Automation Software. |
| [`PostHog/posthog`](https://github.com/PostHog/posthog) | NOASSERTION (unclear) | active | 2026-12-10 | :hedgehog: PostHog is the leading platform for building self-driving products. Our developer tools – AI… |

These are catalogue rows verified on 2026-12-10; the licence shown is what GitHub reports. Read a licence before copying code, and prefer the repository's own documentation over any summary. The generic method for this discipline is [`skills/marketing-growth/SKILL.md`](../../marketing-growth/SKILL.md); this file is the app-specific procedure derived from it and from these sources.

---

Generated by `tools/build_atlas.py` from `tools/atlas_source.py` and `app/data/catalogue.json`. Do not edit by hand.
