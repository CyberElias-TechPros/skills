---
name: product-discovery-and-scope
description: Turn a vague request into a scoped slice with user stories, acceptance criteria, explicit non-goals and a release order — and say no to the parts that do… Use when working on PD-20 concerns in the Skills Directory repository; 12 verified sources, this app's gates and its anti-patterns.
license: CC-BY-4.0
version: "1.0.0"
metadata:
  pack: PD-20
  areas: S1, P1, P3, P4
  domain-master: skills/product-discovery/SKILL.md
---

# Product discovery, scope and acceptance

Turn a vague request into a scoped slice with user stories, acceptance criteria, explicit non-goals and a release order — and say no to the parts that do not earn their place.

## When to use this

- A feature request arrives without acceptance criteria.
- Two people disagree about what 'done' means.
- A release is growing and nobody can name what was cut.

## What this app already does

- The product's own planning vocabulary lives in `app-planning/`: 72 areas, each with a purpose, requirement, acceptance test, risks and an accountable role.
- `planner/` turns an idea plus answers into a gated plan; `planner/diff.py` diffs versions, so a scope change is a reviewable object rather than a conversation.
- The catalogue's promise is dated and checkable: any claim added to it must carry the same kind of evidence (`app/data/catalogue.json` → `v`).

## Procedure

1. Write the job in one sentence a stranger could repeat, then list the three things this slice refuses to be (non-goals).
2. Name the user, the trigger and the observable outcome; if the outcome is not observable, it is a feature, not a story.
3. Give every story an acceptance line that a test could encode, and a failure line that says what the user sees when it goes wrong.
4. Slice by risk first: the part that could invalidate the design ships before the polish.
5. Map the slice to planning areas in `app-planning/` and mark the conditional ones whose trigger does not fire — an unmarked conditional area is an unowned risk.
6. Record the decision and its date in the plan; the diff is the changelog.

## Gates — none of these may fail

```console
python3 -m unittest discover -s planner/tests -t .
python3 tools/build_atlas.py --check
```

## Anti-patterns in this app

- Acceptance criteria that restate the implementation ('a button exists') instead of the outcome.
- A 'phase 2' list with no owner, no date and no trigger — that is a wish, not scope.
- Discovery that never kills anything: if nothing was cut, the research did not happen.

## Sources — 12 verified repositories

| Repository | Licence | State | Verified | What it is |
|---|---|---|---|---|
| [`cookiy-ai/user-research-skill`](https://github.com/cookiy-ai/user-research-skill) | MIT (permissive) | active | 2026-12-10 | Cookiy AI Skill for AI agents (Claude, Codex, Cursor, OpenClaw) — end-to-end user research: AI interviews,… |
| [`remram44/taguette`](https://github.com/remram44/taguette) | BSD-3-Clause (permissive) | active | 2026-12-10 | Free and open source qualitative research tool -- MIRROR OF GITLAB REPOSITORY |
| [`excalidraw/excalidraw`](https://github.com/excalidraw/excalidraw) | MIT (permissive) | active | 2026-12-10 | Virtual whiteboard for sketching hand-drawn like diagrams |
| [`makeplane/plane`](https://github.com/makeplane/plane) | AGPL-3.0 (strong) | active | 2026-12-10 | 🔥🔥🔥 Open-source Jira, Linear, Monday, and ClickUp alternative. Plane is a modern project management platform… |
| [`plausible/analytics`](https://github.com/plausible/analytics) | AGPL-3.0 (strong) | active | 2026-12-10 | Open source, privacy-first web analytics. Lightweight, cookie-free Google Analytics alternative. Self-hosted… |
| [`nocodb/nocodb`](https://github.com/nocodb/nocodb) | NOASSERTION (unclear) | active | 2026-12-10 | 🔥 🔥 🔥 A Free & Self-hostable Airtable Alternative |
| [`umami-software/umami`](https://github.com/umami-software/umami) | MIT (permissive) | active | 2026-12-10 | Umami is a privacy-first web and product analytics platform. Traffic, campaigns, behavior, conversions, and… |
| [`onurakpolat/awesome-analytics`](https://github.com/onurakpolat/awesome-analytics) | MIT (permissive) | active | 2026-12-10 | A curated list of analytics frameworks, software and other tools. |
| [`dend/awesome-product-management`](https://github.com/dend/awesome-product-management) | CC0-1.0 (permissive) | active | 2026-12-10 | 🚀 A curated list of awesome resources for product/program managers to learn and grow. |
| [`jgraph/drawio`](https://github.com/jgraph/drawio) | Apache-2.0 (permissive) | active | 2026-12-10 | draw.io is a JavaScript, client-side editor for general diagramming. |
| [`formbricks/formbricks`](https://github.com/formbricks/formbricks) | NOASSERTION (unclear) | active | 2026-12-10 | The Open Source Qualtrics Alternative |
| [`openreplay/openreplay`](https://github.com/openreplay/openreplay) | NOASSERTION (unclear) | active | 2026-12-10 | Session replay, cobrowsing and product analytics you can self-host. Best for reproducing issues and iterating… |

These are catalogue rows verified on 2026-12-10; the licence shown is what GitHub reports. Read a licence before copying code, and prefer the repository's own documentation over any summary. The generic method for this discipline is [`skills/product-discovery/SKILL.md`](../../product-discovery/SKILL.md); this file is the app-specific procedure derived from it and from these sources.

---

Generated by `tools/build_atlas.py` from `tools/atlas_source.py` and `app/data/catalogue.json`. Do not edit by hand.
