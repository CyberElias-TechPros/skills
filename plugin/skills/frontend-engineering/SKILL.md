---
name: frontend-engineering
description: Use when building browser or cross-platform client code — rendering strategy, state, data fetching, performance budgets, framework patterns (React/Next.js/Vue) and browser-level debugging. Synthesised from eight agent skills on frontend, framework and design-to-code practice.
license: CC-BY-4.0
version: "1.0.0"
---

# Frontend engineering — master skill

The frontend is where latency, accessibility and business logic become visible to a user. This skill
covers the decisions that keep it fast, correct and maintainable across frameworks.

## When to use this

- Choosing a rendering or state strategy, or reviewing one.
- Building a new surface, flow or component.
- A page is slow, flaky or behaves differently across devices.

## Decide the rendering model before the framework

| Need | Model | Cost |
| --- | --- | --- |
| SEO + fast first paint, content mostly static | Static/ISR | Staleness |
| Personalised, auth-gated | Server-rendered with session | Server cost, cache complexity |
| Highly interactive after load | Client-rendered shell + data | Blank-screen risk, bundle size |
| Offline or unreliable network | Local-first with sync | Conflict resolution |

Rules that survive frameworks:

- **Server state and client state are different problems.** Use a data-caching layer for server state
  (query cache, revalidation), and local state only for UI intent.
- **Fetch on the server when you can, on the client when you must.** Waterfalls are the most common
  cause of a slow first render.
- **Stream or defer non-critical work**; do not block the first meaningful paint on analytics.
- **Treat the URL as state** for anything shareable: filters, tabs, pagination.

## Performance budgets

Set these before writing code, and enforce them in CI:

| Metric | Budget | Measured |
| --- | --- | --- |
| LCP (mobile, mid-range, 4G) | < 2.5s | Field data, not lab only |
| INP | < 200ms | Real interactions |
| CLS | < 0.1 | Layout shifts |
| JS shipped, initial route | < 170KB gzip | Bundle analysis |
| Fonts | ≤ 2 families, subset, `swap` | Network panel |
| Images | AVIF/WebP, explicit dimensions | Lighthouse |

Levers, in order of payoff: less JavaScript, fewer third-party scripts, image and font discipline,
caching and CDN, then rendering changes.

## Component practice

- Components take **data in, events out**; no hidden fetching inside a presentational component.
- One component, one reason to change. Split by responsibility, not by line count.
- **Error boundaries** around every async region, with a recovery action.
- **Skeletons over spinners** where layout is known; spinners where it is not.
- **Never block the entire page** for one widget's failure.
- Keep accessibility in the component, not in a later pass: focus, labels, roles, announcements.

## Forms and validation

- Validate on the client for feedback, on the server for truth. Never trust the client.
- Keep input state local; submit once; disable only while in flight.
- Preserve user input across navigation and error; losing it is a support ticket.
- Show errors next to the field and move focus to the first one.

## Security in the client

- **Never put secrets in the client.** Anything shipped is public.
- Escape or sanitise anything rendered as HTML; prefer text nodes.
- Set a Content Security Policy; treat third-party scripts as supply-chain risk.
- Cookies: `HttpOnly`, `Secure`, `SameSite`; avoid storing tokens in `localStorage` where XSS matters.
- Authorisation is enforced on the server; hidden buttons are not access control.

## Debugging workflow

1. Reproduce on the device and network users actually have (throttle to 4G, mid-range CPU).
2. Read the performance trace before optimising: which long task, which render, which resource.
3. Check the network waterfall for waterfalls (sequential fetches) and blocking third parties.
4. Check the bundle: what is actually shipped to this route.
5. Check re-renders: state shape and memoisation, not blanket memo.
6. Fix the cause; measure again; record the number in the PR.

## Anti-patterns

- Global state for server data.
- `useEffect` chains that re-implement a data layer.
- Five analytics scripts before first paint.
- Layout shift from unset image dimensions.
- Custom controls without keyboard support.
- A design system that ships every component to every route.

## Verification

- [ ] Budgets met on a mid-range device and a throttled network
- [ ] No hydration or console errors
- [ ] Every async region has loading, empty, error and retry states
- [ ] Keyboard and screen-reader pass on the core task
- [ ] No secrets, no unsanitised HTML, CSP present
- [ ] Bundle reviewed for this route
- [ ] Works on the oldest supported browser/OS in your matrix

## What the merge took from where

- **Next.js App Router patterns and Tailwind design-system practice** — wshobson/agents.
- **Senior frontend engineering** — Alireza Rezvani.
- **Framework depth (Vue, Next.js)** — Jeffallan.
- **Framework accessibility and design-to-code** — Community-Access and plugin87.
- **Browser-level debugging with DevTools** — Addy Osmani.
- **Added here** — the rendering-decision table, the budget table with measurement method, and the
  security section.

## Sources

| Source repository | Original skill | Stars | Licence | Vendored copy |
| --- | --- | --- | --- | --- |
| [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) | `skills/browser-testing-with-devtools/SKILL.md` | 123827 | MIT | `sources/addyosmani--browser-testing-with-devtools.md` |
| [wshobson/agents](https://github.com/wshobson/agents) | `plugins/frontend-mobile-development/skills/nextjs-app-router-patterns/SKILL.md` | 43392 | MIT | `sources/wshobson--plugins-frontend-mobile-development-nextjs-app-router-patterns.md` |
| [wshobson/agents](https://github.com/wshobson/agents) | `plugins/frontend-mobile-development/skills/tailwind-design-system/SKILL.md` | 43392 | MIT | `sources/wshobson--plugins-frontend-mobile-development-tailwind-design-system.md` |
| [alirezarezvani/claude-skills](https://github.com/alirezarezvani/claude-skills) | `engineering-team/skills/senior-frontend/SKILL.md` | 31112 | MIT | `sources/alirezarezvani--engineering-team-senior-frontend.md` |
| [Jeffallan/claude-skills](https://github.com/Jeffallan/claude-skills) | `plugin/skills/vue-expert-js/SKILL.md` | 12643 | MIT | `sources/jeffallan--plugin-vue-expert-js.md` |
| [Jeffallan/claude-skills](https://github.com/Jeffallan/claude-skills) | `plugin/skills/nextjs-developer/SKILL.md` | 12643 | MIT | `sources/jeffallan--plugin-nextjs-developer.md` |
| [plugin87/ux-ui-agent-skills](https://github.com/plugin87/ux-ui-agent-skills) | `.claude/skills/design-code/SKILL.md` | 3301 | MIT | `sources/plugin87--claude-design-code.md` |
| [Community-Access/accessibility-agents](https://github.com/Community-Access/accessibility-agents) | `skills/kb-framework-accessibility/SKILL.md` | 470 | MIT | `sources/community-access--kb-framework-accessibility.md` |

All sources are MIT licensed; full text and copyright notices in [`/THIRD-PARTY-NOTICES.md`](../../THIRD-PARTY-NOTICES.md).

---

## Repository pack (FE-20) — verified 2026-12-10

Twenty links, chosen by hand and checked on the date above. They are pointers, not endorsements: nothing here was executed, and no licence assumption is safe until you read the repository's own file.

| # | Repository | What it is | Licence | State |
|---|---|---|---|---|
| 1 | [next.js](https://github.com/vercel/next.js) | Framework / library | MIT | active |
| 2 | [vite](https://github.com/vitejs/vite) | Framework / library | MIT | active |
| 3 | [TypeScript](https://github.com/microsoft/TypeScript) | Framework / library | Apache-2.0 | active |
| 4 | [zod](https://github.com/colinhacks/zod) | Framework / library | MIT | active |
| 5 | [query](https://github.com/TanStack/query) | Framework / library | MIT | active |
| 6 | [react](https://github.com/facebook/react) | Framework / library | MIT | active |
| 7 | [angular](https://github.com/angular/angular) | Framework / library | MIT | active |
| 8 | [svelte](https://github.com/sveltejs/svelte) | Framework / library | MIT | active |
| 9 | [nuxt](https://github.com/nuxt/nuxt) | Framework / library | MIT | active |
| 10 | [zustand](https://github.com/pmndrs/zustand) | Framework / library | MIT | active |
| 11 | [core](https://github.com/vuejs/core) | Framework / library | MIT | active |
| 12 | [astro](https://github.com/withastro/astro) | Framework / library | NOASSERTION | active |
| 13 | [react-hook-form](https://github.com/react-hook-form/react-hook-form) | Framework / library | MIT | active |
| 14 | [postcss](https://github.com/postcss/postcss) | Framework / library | MIT | active |
| 15 | [biome](https://github.com/biomejs/biome) | Testing / evaluation tool | Apache-2.0 | active |
| 16 | [kit](https://github.com/sveltejs/kit) | Framework / library | MIT | active |
| 17 | [million](https://github.com/aidenybai/million) | Framework / library | MIT | active |
| 18 | [rspack](https://github.com/web-infra-dev/rspack) | Framework / library | MIT | active |
| 19 | [redux-toolkit](https://github.com/reduxjs/redux-toolkit) | Framework / library | MIT | active |
| 20 | [unocss](https://github.com/unocss/unocss) | Framework / library | NOASSERTION | active |

Roles that draw on this pack: `B2` `B3` `B6` `C1` `C3` `C4` `C11`.

Ask the whole directory with `skillrouter ask "…"`, or call the `search_repositories` MCP tool.
