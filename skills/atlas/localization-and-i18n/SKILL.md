---
name: localization-and-i18n
description: Ship an interface that survives translation: externalised strings, no concatenation, locale-aware dates and numbers, and a fallback that never renders a key. Use when working on UX-20 concerns in the Skills Directory repository; 12 verified sources, this app's gates and its anti-patterns.
license: CC-BY-4.0
version: "1.0.0"
metadata:
  pack: UX-20
  areas: P11
  domain-master: skills/ux-ui-design/SKILL.md
---

# Localisation and internationalisation

Ship an interface that survives translation: externalised strings, no concatenation, locale-aware dates and numbers, and a fallback that never renders a key.

## When to use this

- Adding user-visible text to either surface.
- Adding a language or a locale-specific format.
- A translation shows a raw key, broken grammar or an overflowing label.

## What this app already does

- The catalogue translates on the client with `app/i18n.js` (501 keys) and `app/lang.js`; the product is English only, deliberately.
- Content — repository names, descriptions, role and pack titles — is English by design and is not machine-translated; `docs/I18N.md` explains why.
- The HTML `lang` attribute follows the chosen language, and the prerendered pages are English because crawlers get one document per URL.

## Procedure

1. Put every string in the dictionary with a key that describes intent, not the English words.
2. Use placeholders with names (`{n}`), never string concatenation or plural guessing.
3. Format dates, numbers and currency with `Intl`, not with hand-built strings.
4. Leave room: assume +30% length in buttons, tabs and headings.
5. Check the fallback: a missing key must show English, not `undefined` or the key.
6. For right-to-left, mirror layout with logical properties, not per-component overrides.

## Gates — none of these may fail

```console
cd app && npm test
python3 -m unittest discover -s app/tests -t .
```

## Anti-patterns in this app

- Translating content data (names, descriptions) with a machine and shipping it silently.
- Splitting a sentence around a link into two keys.
- Assuming English is the longest string.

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
