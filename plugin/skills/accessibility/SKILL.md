---
name: accessibility
description: Use when building or auditing an interface for accessibility — WCAG 2.2 conformance, ARIA, contrast, forms, keyboard and screen-reader testing, cognitive accessibility and accessibility statements. Synthesised from ten agent skills on accessibility engineering and audit.
license: CC-BY-4.0
version: "1.0.0"
---

# Accessibility — master skill

Accessibility is a correctness property. It is also law in a growing number of markets, and it is
cheaper by an order of magnitude when built into components than when retrofitted.

**Target: WCAG 2.2 AA**, unless a contract or regulator demands AAA on specific criteria.

## When to use this

- Every screen, every component, every release.
- Before any submission to a store or a public-sector buyer.
- When writing an accessibility statement or responding to a complaint.

## The four principles, as tests

| Principle | The test you actually run |
| --- | --- |
| Perceivable | Can it be understood without sight, or with low vision, or without colour? |
| Operable | Can it be driven by keyboard, switch, voice — with no traps? |
| Understandable | Can a first-time, stressed or low-literacy user predict what happens? |
| Robust | Does it work with assistive technology and at 200% zoom? |

## Non-negotiables

- **Semantic HTML first.** A `<button>` before a `<div role="button">`; a `<label>` before
  `aria-label`. ARIA repairs what semantics could not express — it never replaces them.
- **Visible focus** on every interactive element, with sufficient contrast against every background.
- **Keyboard path** through the whole task, including modals (focus trapped inside, escape closes,
  focus returns to the trigger).
- **Names for controls**: accessible name for every input, button, link and icon-only action.
- **Errors announced**: associate messages with fields, announce on submit, never rely on red alone.
- **Contrast**: 4.5:1 body text, 3:1 large text and UI boundaries. Measure the rendered colours.
- **Text scaling** to 200% without loss of content or function; no fixed-height text containers.
- **Motion** respects `prefers-reduced-motion`; nothing flashes more than three times per second.
- **Captions and transcripts** for any audio or video with meaning.
- **No keyboard traps**, no autoplay with sound, no time limits without extension.

## Forms

1. Label every field, visibly, and programmatically.
2. Mark required and optional in text, not with an asterisk alone.
3. Validate on submit and on blur — not on every keystroke.
4. Put the error next to the field, describe the fix, and move focus to the first error.
5. Never disable submit silently; explain what is missing.
6. Group related fields with `fieldset`/`legend`; use `autocomplete` tokens for personal data.

## ARIA rules

- Do not use ARIA if a native element exists.
- Roles must be complete: a role without its required states and properties is worse than none.
- `aria-live` for asynchronous status; keep polite unless it is urgent.
- `aria-expanded`, `aria-controls`, `aria-selected` must change with the UI, not be set once.
- Hidden content: `hidden` or `display:none`; do not leave focusable elements visually hidden.
- Test with a screen reader after any ARIA change — automated tools cannot validate semantics.

## Cognitive accessibility

- One idea per screen; progressive disclosure over density.
- Plain language, short sentences, and a consistent vocabulary (no synonyms for the same action).
- Forgiving input: accept formats, confirm rather than block, allow undo.
- No memory tests: show what was entered, keep context on return.
- Clear timeouts with extension; warn before expiry.

## Testing matrix

| Layer | Method | Catches |
| --- | --- | --- |
| Automated | axe/Lighthouse in CI | ~30–40%: contrast, names, landmarks |
| Manual keyboard | Tab/Shift-Tab/Enter/Escape through each task | Focus order, traps, invisible focus |
| Screen reader | NVDA+Firefox, VoiceOver+Safari, TalkBack+Chrome | Semantics, announcements, live regions |
| Zoom/reflow | 200% and 400% at 320px | Clipping, horizontal scroll, fixed heights |
| Assistive-tech users | 3–5 participants on real tasks | Everything the above misses |
| Cognitive walkthrough | Plain-language and comprehension check | Jargon, memory load, unclear errors |

## Accessibility statements and conformance

- Publish a statement: conformance level, date of last audit, known exceptions, contact route.
- Keep an audit trail: what was tested, with what tools, against which criteria, by whom.
- Overlays and widgets do not achieve conformance; they add a second interface to maintain.
- Track legal obligations per market — the European Accessibility Act and equivalents make this
  enforceable, not aspirational.

## Anti-patterns

- `aria-label` on everything to silence a scanner.
- Positive `tabindex`, or `outline: none` without a replacement.
- Placeholder as a label.
- Colour-only validation.
- "Accessibility sprint" before launch instead of components that are correct by default.
- Testing only on a large screen with a mouse.

## Verification

- [ ] Automated scan clean of critical issues
- [ ] Full keyboard pass on every core task
- [ ] Screen-reader pass on the core task, on the platform users actually use
- [ ] Contrast measured on rendered UI for all text and boundaries
- [ ] 200% zoom and 320px reflow without loss
- [ ] Forms: labels, errors, focus management
- [ ] Motion and animation safe under reduced-motion
- [ ] Statement published, with exceptions listed honestly
- [ ] CI gate prevents regression on new components

## What the merge took from where

- **Core contract, ARIA, contrast, forms, cognitive accessibility** — Community-Access
  accessibility-agents (the deepest single source).
- **WCAG audit patterns and screen-reader testing** — wshobson/agents.
- **Accessibility engineering practice** — Addy Osmani.
- **Audit workflow** — plugin87 and Alireza Rezvani's a11y-audit.
- **Accessibility testing in QA** — Petr Kindlmann's qa-skills.
- **Added here** — the testing matrix with what each layer catches, and the conformance-evidence
  discipline.

## Sources

| Source repository | Original skill | Stars | Licence | Vendored copy |
| --- | --- | --- | --- | --- |
| [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) | `skills/accessibility-engineering/SKILL.md` | 123827 | MIT | `sources/addyosmani--accessibility-engineering.md` |
| [wshobson/agents](https://github.com/wshobson/agents) | `plugins/accessibility-compliance/skills/wcag-audit-patterns/SKILL.md` | 43392 | MIT | `sources/wshobson--plugins-accessibility-compliance-wcag-audit-patterns.md` |
| [wshobson/agents](https://github.com/wshobson/agents) | `plugins/accessibility-compliance/skills/screen-reader-testing/SKILL.md` | 43392 | MIT | `sources/wshobson--plugins-accessibility-compliance-screen-reader-testing.md` |
| [plugin87/ux-ui-agent-skills](https://github.com/plugin87/ux-ui-agent-skills) | `.claude/skills/a11y-audit/SKILL.md` | 3301 | MIT | `sources/plugin87--claude-a11y-audit.md` |
| [Community-Access/accessibility-agents](https://github.com/Community-Access/accessibility-agents) | `skills/a11y-core/SKILL.md` | 470 | MIT | `sources/community-access--a11y-core.md` |
| [Community-Access/accessibility-agents](https://github.com/Community-Access/accessibility-agents) | `skills/aria-specialist/SKILL.md` | 470 | MIT | `sources/community-access--aria-specialist.md` |
| [Community-Access/accessibility-agents](https://github.com/Community-Access/accessibility-agents) | `skills/contrast-master/SKILL.md` | 470 | MIT | `sources/community-access--contrast-master.md` |
| [Community-Access/accessibility-agents](https://github.com/Community-Access/accessibility-agents) | `skills/forms-specialist/SKILL.md` | 470 | MIT | `sources/community-access--forms-specialist.md` |
| [Community-Access/accessibility-agents](https://github.com/Community-Access/accessibility-agents) | `skills/cognitive-accessibility/SKILL.md` | 470 | MIT | `sources/community-access--cognitive-accessibility.md` |
| [petrkindlmann/qa-skills](https://github.com/petrkindlmann/qa-skills) | `skills/accessibility-testing/SKILL.md` | 341 | MIT | `sources/petrkindlmann--accessibility-testing.md` |

All sources are MIT licensed; full text and copyright notices in [`/THIRD-PARTY-NOTICES.md`](../../THIRD-PARTY-NOTICES.md).

---

## Repository pack (A11Y-20) — verified 2027-01-01

Twenty links, chosen by hand and checked on the date above. They are pointers, not endorsements: nothing here was executed, and no licence assumption is safe until you read the repository's own file.

| # | Repository | What it is | Licence | State |
|---|---|---|---|---|
| 1 | [axe-core](https://github.com/dequelabs/axe-core) | Testing / evaluation tool | MPL-2.0 | active |
| 2 | [wcag](https://github.com/w3c/wcag) | Professional playbook | NOASSERTION | active |
| 3 | [wai-tutorials](https://github.com/w3c/wai-tutorials) | Professional playbook | NO LICENCE | archived |
| 4 | [accessibility-insights-web](https://github.com/microsoft/accessibility-insights-web) | Framework / library | MIT | active |
| 5 | [accessibility-agents](https://github.com/Community-Access/accessibility-agents) | Agent skill | MIT | active |
| 6 | [playwright](https://github.com/microsoft/playwright) | Testing / evaluation tool | Apache-2.0 | active |
| 7 | [lighthouse](https://github.com/GoogleChrome/lighthouse) | Testing / evaluation tool | Apache-2.0 | active |
| 8 | [react-spectrum](https://github.com/adobe/react-spectrum) | Framework / library | Apache-2.0 | active |
| 9 | [open-props](https://github.com/argyleink/open-props) | Framework / library | MIT | active |
| 10 | [pa11y](https://github.com/pa11y/pa11y) | Testing / evaluation tool | LGPL-3.0 | active |
| 11 | [a11yproject.com](https://github.com/a11yproject/a11yproject.com) | Professional playbook | Apache-2.0 | active |
| 12 | [eslint-plugin-jsx-a11y](https://github.com/jsx-eslint/eslint-plugin-jsx-a11y) | Testing / evaluation tool | MIT | active |
| 13 | [dom-testing-library](https://github.com/testing-library/dom-testing-library) | Testing / evaluation tool | MIT | active |
| 14 | [color.js](https://github.com/color-js/color.js) | Framework / library | MIT | active |
| 15 | [aria-practices](https://github.com/w3c/aria-practices) | Professional playbook | NOASSERTION | active |
| 16 | [wai-evaluation-tools-list](https://github.com/w3c/wai-evaluation-tools-list) | Curated catalogue | NO LICENCE | active |
| 17 | [nvda](https://github.com/nvaccess/nvda) | Testing / evaluation tool | NOASSERTION | active |
| 18 | [jest-axe](https://github.com/NickColley/jest-axe) | Testing / evaluation tool | MIT | active |
| 19 | [axe-core-npm](https://github.com/dequelabs/axe-core-npm) | Framework / library | MPL-2.0 | active |
| 20 | [vitest-axe](https://github.com/chaance/vitest-axe) | Testing / evaluation tool | MIT | dormant |

Roles that draw on this pack: `B4` `C10` `H3`.

Ask the whole directory with `skillrouter ask "…"`, or call the `search_repositories` MCP tool.
