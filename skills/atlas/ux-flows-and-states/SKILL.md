---
name: ux-flows-and-states
description: Design the whole path — entry, empty, loading, error, success, return — so no user meets a blank screen or an unexplained failure. Use when working on UX-20 concerns in the Skills Directory repository; 12 verified sources, this app's gates and its anti-patterns.
license: CC-BY-4.0
version: "1.0.0"
metadata:
  pack: UX-20
  areas: P2, P6, P7
  domain-master: skills/ux-ui-design/SKILL.md
---

# UX flows, states and error design

Design the whole path — entry, empty, loading, error, success, return — so no user meets a blank screen or an unexplained failure.

## When to use this

- Adding a view, a dialog or a destructive action.
- A flow can fail (network, permission, validation) and nobody has drawn the failure.
- Users return to a half-finished task and cannot tell where they were.

## What this app already does

- The catalogue app is a single page with hash-and-path routes; every view has a prerendered twin, so the no-JavaScript state must also read correctly (`tools/prerender.py`).
- The planner product is a hash-routed SPA (`planner/product/web/app.js`); it already toasts, strips return parameters and focuses the new heading on route change — keep those invariants when adding views.
- Action handlers are looked up by `data-action`; a button with no handler is a dead end and `app/tests/ui.test.mjs` will not catch it for you.

## Procedure

1. Draw the state table before the screen: entry, empty, loading, partial, error, success, return, and the signed-out case.
2. Decide what the user can do in every error state; an error without a next action is a dead end.
3. Make destructive actions name their object and offer undo or a typed confirmation.
4. Preserve the user's input across the sign-in wall and across a failed submit.
5. Write the copy first: if the sentence is unclear, the flow is unclear.
6. Walk it with the keyboard only, then with a screen reader, then at 200% zoom.

## Gates — none of these may fail

```console
cd app && npm test
python3 -m unittest discover -s app/tests -t .
```

## Anti-patterns in this app

- A spinner where the layout is known — use a skeleton, or nothing at all.
- Toasting an error and leaving the form disabled; always restore the control.
- Confirm dialogs that ask 'are you sure?' without naming what will be lost.

## Sources — 12 verified repositories

| Repository | Licence | State | Verified | What it is |
|---|---|---|---|---|
| [`ant-design/ant-design`](https://github.com/ant-design/ant-design) | MIT (permissive) | active | 2026-12-10 | An enterprise-class UI design language and React UI library |
| [`excalidraw/excalidraw`](https://github.com/excalidraw/excalidraw) | MIT (permissive) | active | 2026-12-10 | Virtual whiteboard for sketching hand-drawn like diagrams |
| [`mui/material-ui`](https://github.com/mui/material-ui) | MIT (permissive) | active | 2026-12-10 | Material UI: Comprehensive React component library that implements Google's Material Design. Free forever. |
| [`penpot/penpot`](https://github.com/penpot/penpot) | MPL-2.0 (weak) | active | 2026-12-10 | Penpot: The open-source design platform for Product teams that need scalable collaboration. |
| [`storybookjs/storybook`](https://github.com/storybookjs/storybook) | MIT (permissive) | active | 2026-12-10 | Storybook is the industry standard workshop for building, documenting, and testing UI components in isolation |
| [`tailwindlabs/tailwindcss`](https://github.com/tailwindlabs/tailwindcss) | MIT (permissive) | active | 2026-12-10 | A utility-first CSS framework for rapid UI development. |
| [`shadcn-ui/ui`](https://github.com/shadcn-ui/ui) | MIT (permissive) | active | 2026-12-10 | Composable, accessible components with thoughtful defaults. Build your own component library with code you… |
| [`chakra-ui/chakra-ui`](https://github.com/chakra-ui/chakra-ui) | MIT (permissive) | active | 2026-12-10 | Chakra UI is a component system for building SaaS products with speed ⚡️ |
| [`tailwindlabs/headlessui`](https://github.com/tailwindlabs/headlessui) | MIT (permissive) | active | 2026-12-10 | Completely unstyled, fully accessible UI components, designed to integrate beautifully with Tailwind CSS. |
| [`heroui-inc/heroui`](https://github.com/heroui-inc/heroui) | Apache-2.0 (permissive) | active | 2026-12-10 | 🚀 Beautiful, fast and modern React UI library. (Previously NextUI) |
| [`airbnb/lottie-web`](https://github.com/airbnb/lottie-web) | MIT (permissive) | active | 2026-12-10 | Render After Effects animations natively on Web, Android and iOS, and React Native. http://airbnb.io/lottie/ |
| [`magicuidesign/magicui`](https://github.com/magicuidesign/magicui) | MIT (permissive) | active | 2026-12-10 | UI Library for Design Engineers. Animated components and effects you can copy and paste into your apps. Free.… |

These are catalogue rows verified on 2026-12-10; the licence shown is what GitHub reports. Read a licence before copying code, and prefer the repository's own documentation over any summary. The generic method for this discipline is [`skills/ux-ui-design/SKILL.md`](../../ux-ui-design/SKILL.md); this file is the app-specific procedure derived from it and from these sources.

---

Generated by `tools/build_atlas.py` from `tools/atlas_source.py` and `app/data/catalogue.json`. Do not edit by hand.
