---
name: ux-ui-design
description: Use when designing or reviewing an interface — flows, states, design systems, tokens, visual foundations, design QA and design-to-code handoff. Synthesised from eight agent skills on design systems, visual design and design quality assurance.
license: CC-BY-4.0
version: "1.0.0"
---

# UX and UI design — master skill

Design decides what the product asks of a person. This skill covers the decisions that make an
interface usable, consistent and buildable: sequence, states, tokens, components and the handoff to
code.

## When to use this

- Designing a new flow or screen, or reviewing one before it is built.
- Starting, extending or auditing a design system.
- Reviewing a build for visual and interaction quality ("design QA").

## Sequence before surface

1. **Name the task and the trigger.** Who arrives, from where, wanting what, with how much patience.
2. **Draw the flow, not the screen.** Entry points, decision points, exits, and every place a person
   can get stuck.
3. **Design the states first**: empty, loading, partial, error, offline, permission-denied,
   rate-limited, success. A screen without states is a mockup, not a design.
4. **Only then** choose layout, type and colour.
5. **Test with five people** on the built or prototyped flow, on the device they actually use.

## Information architecture

- One primary action per screen; if there are two, the screen is two screens.
- Navigation should be predictable, not clever: the back behaviour, deep links and notifications
  must all land somewhere sensible.
- Search beats navigation once content exceeds what a person will browse.
- Every screen needs an owner in the inventory, or it becomes an orphan.

## Design tokens

- **Three layers only**: primitive (raw values) → semantic (purpose, e.g. `surface-danger`) →
  component (scoped). Never let a component reference a primitive directly.
- **Name by role, not appearance.** `text-secondary` survives a redesign; `grey-500` does not.
- **Tokens carry accessibility**: contrast pairs are defined, not discovered. Test the token pair,
  not the mockup.
- **One source of truth**: tokens live in a file that both design and code consume. Drift is a
  process failure, not a discipline problem.
- Version tokens. A breaking token change is a migration, with a deprecation window.

## Components

- Start with 8–15 components; add only when a second use appears.
- Every component needs: default, hover, focus-visible, active, disabled, loading, error, empty, and
  (where relevant) read-only and dense.
- **Focus states are not optional** and must be visible on every background.
- Component API in code should mirror the design properties; if designers cannot express a variant,
  developers invent one.
- Deprecate loudly: mark, document the replacement, and set a removal date.

## Visual foundations

- **Type scale** of 5–7 sizes with a line-height rhythm; body text at 16px minimum on mobile, and
  no body text below 14px anywhere.
- **Contrast**: 4.5:1 for body text, 3:1 for large text and UI boundaries. Measure, do not eyeball.
- **Spacing** on a single 4px or 8px scale; inconsistent spacing is the most visible sign of an
  unfinished product.
- **Colour is never the only signal** — pair with icon, text or position.
- **Motion** short (150–250ms), purposeful and disabled under `prefers-reduced-motion`.
- **Dark mode** is a token problem, not a filter. Decide whether you support it before you ship.

## Design QA

Run before every release, on a real device:

- [ ] Every state exists and is reachable (force the error, the empty and the offline path)
- [ ] Keyboard-only pass: focus order, visible focus, no traps, escape works
- [ ] Screen-reader pass on the core task
- [ ] Contrast measured on the built UI, not the mockup
- [ ] Text scaling to 200% without clipping
- [ ] Layout at 320px width and on a low-end device
- [ ] Longest realistic content (long names, translated strings, big numbers)
- [ ] Touch targets ≥ 44×44px with adequate spacing
- [ ] Loading and error copy present, honest, and actionable
- [ ] No layout shift when data arrives

## Design-to-code handoff

- Hand over **tokens and states**, not screenshots. A screenshot cannot express an error state.
- Name the interaction: what happens on tap, on long-press, on submit, on failure, on retry.
- Annotate the non-obvious: focus management, scroll restoration, announcement text for assistive
  technology.
- Review the build, not the file: a design is done when it renders correctly with real data.

## Anti-patterns

- Happy-path-only design; the error state improvised by an engineer at 6pm.
- A design system larger than the product.
- Colour-only status indicators.
- Placeholder text in shipped UI.
- Custom controls that break platform conventions without a reason.
- Motion that costs battery on a mid-range Android.
- "We'll fix accessibility after launch" — it costs three times as much and usually never happens.

## What the merge took from where

- **Design-system patterns and visual foundations** — wshobson/agents UI design skills.
- **Token architecture, design QA and design-to-code** — plugin87's UX/UI agent skills.
- **Design-system audit and knowledge base** — Community-Access accessibility-agents.
- **UI design system** — Alireza Rezvani's product-team skill.
- **Added here** — the state-first sequence, the pre-release design QA checklist, and the
  token-to-contrast rule.

## Sources

| Source repository | Original skill | Stars | Licence | Vendored copy |
| --- | --- | --- | --- | --- |
| [wshobson/agents](https://github.com/wshobson/agents) | `plugins/ui-design/skills/visual-design-foundations/SKILL.md` | 43392 | MIT | `sources/wshobson--plugins-ui-design-visual-design-foundations.md` |
| [wshobson/agents](https://github.com/wshobson/agents) | `plugins/ui-design/skills/design-system-patterns/SKILL.md` | 43392 | MIT | `sources/wshobson--plugins-ui-design-design-system-patterns.md` |
| [alirezarezvani/claude-skills](https://github.com/alirezarezvani/claude-skills) | `product-team/skills/ui-design-system/SKILL.md` | 31112 | MIT | `sources/alirezarezvani--product-team-ui-design-system.md` |
| [plugin87/ux-ui-agent-skills](https://github.com/plugin87/ux-ui-agent-skills) | `.claude/skills/design-tokens/SKILL.md` | 3301 | MIT | `sources/plugin87--claude-design-tokens.md` |
| [plugin87/ux-ui-agent-skills](https://github.com/plugin87/ux-ui-agent-skills) | `.claude/skills/design-qa/SKILL.md` | 3301 | MIT | `sources/plugin87--claude-design-qa.md` |
| [plugin87/ux-ui-agent-skills](https://github.com/plugin87/ux-ui-agent-skills) | `.claude/skills/design-code/SKILL.md` | 3301 | MIT | `sources/plugin87--claude-design-code.md` |
| [Community-Access/accessibility-agents](https://github.com/Community-Access/accessibility-agents) | `skills/design-system-auditor/SKILL.md` | 470 | MIT | `sources/community-access--design-system-auditor.md` |
| [Community-Access/accessibility-agents](https://github.com/Community-Access/accessibility-agents) | `skills/kb-design-system/SKILL.md` | 470 | MIT | `sources/community-access--kb-design-system.md` |

All sources are MIT licensed; full text and copyright notices in [`/THIRD-PARTY-NOTICES.md`](../../THIRD-PARTY-NOTICES.md).

---

## Repository pack (UX-20) — verified 2027-01-01

Twenty links, chosen by hand and checked on the date above. They are pointers, not endorsements: nothing here was executed, and no licence assumption is safe until you read the repository's own file.

| # | Repository | What it is | Licence | State |
|---|---|---|---|---|
| 1 | [ui](https://github.com/shadcn-ui/ui) | Framework / library | MIT | active |
| 2 | [storybook](https://github.com/storybookjs/storybook) | Testing / evaluation tool | MIT | active |
| 3 | [style-dictionary](https://github.com/style-dictionary/style-dictionary) | Framework / library | Apache-2.0 | active |
| 4 | [ux-ui-agent-skills](https://github.com/plugin87/ux-ui-agent-skills) | Agent skill | MIT | active |
| 5 | [penpot](https://github.com/penpot/penpot) | Framework / library | MPL-2.0 | active |
| 6 | [excalidraw](https://github.com/excalidraw/excalidraw) | Framework / library | MIT | active |
| 7 | [ant-design](https://github.com/ant-design/ant-design) | Framework / library | MIT | active |
| 8 | [material-ui](https://github.com/mui/material-ui) | Framework / library | MIT | active |
| 9 | [tailwindcss](https://github.com/tailwindlabs/tailwindcss) | Framework / library | MIT | active |
| 10 | [tldraw](https://github.com/tldraw/tldraw) | Framework / library | NOASSERTION | active |
| 11 | [chakra-ui](https://github.com/chakra-ui/chakra-ui) | Framework / library | MIT | active |
| 12 | [motion](https://github.com/motiondivision/motion) | Framework / library | MIT | active |
| 13 | [mantine](https://github.com/mantinedev/mantine) | Framework / library | MIT | active |
| 14 | [heroui](https://github.com/heroui-inc/heroui) | Framework / library | Apache-2.0 | active |
| 15 | [headlessui](https://github.com/tailwindlabs/headlessui) | Framework / library | MIT | active |
| 16 | [magicui](https://github.com/magicuidesign/magicui) | Framework / library | MIT | active |
| 17 | [primitives](https://github.com/radix-ui/primitives) | Framework / library | MIT | active |
| 18 | [react-spectrum](https://github.com/adobe/react-spectrum) | Framework / library | Apache-2.0 | active |
| 19 | [lottie-web](https://github.com/airbnb/lottie-web) | Framework / library | MIT | dormant |
| 20 | [GSAP](https://github.com/greensock/GSAP) | Framework / library | NO LICENCE | active |

Roles that draw on this pack: `A5` `A8` `B1` `B2` `B3` `B4` `B5` `B6` `C1`.

Ask the whole directory with `skillrouter ask "…"`, or call the `search_repositories` MCP tool.
