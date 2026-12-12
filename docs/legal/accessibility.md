# Accessibility

The target is **WCAG 2.2 level AA**. This page says what has been tested, on what, and where the gaps
are — because an accessibility statement that only lists successes is marketing.

## What has been tested, and how

- **The catalogue app**, in a real browser (Chromium, via Playwright), on every route the browser suite
  visits: automated `axe-core` scans with **zero** violations as a release gate, in the **light and
  dark** themes, on `/`, `/roles/` and `/plan/`.
- **Contrast** is checked by hand for the palette: text on paper, text on card, tabs, role identifiers
  and the amber accent, in both themes. The light-theme accent is `#6b4700` (7.74:1 on the page
  background); the dark theme's worst pair is 5.41:1.
- **Keyboard**: the search field, every tab, every link and the theme and language controls are
  reachable in order, and focus is visible.
- **Without JavaScript**: every catalogue page is a document with headings, links and the row's facts,
  so the content does not depend on script.
- **Lighthouse** accessibility budget is ≥ 0.93 in CI, and the live site is measured again after each
  deploy.
- **Contrast is not the only test.** The browser suite also checks that a heading exists on a row page,
  that the search field receives focus, and that the plan status is announced rather than only coloured.

## What has not been tested — the honest list

- **The planner product's interface** has not had an axe pass. It is keyboard-usable and its forms are
  labelled, but it has not been audited, so it should not be described as WCAG AA yet.
- **Screen-reader passes** with NVDA, JAWS and VoiceOver have not been recorded. Automated tests are
  not a substitute for a person using the app.
- **Zoom and reflow** at 400% have not been measured on a phone.
- **The Android WebView** is the same HTML, but talkback behaviour has not been verified on a device.

## Reporting a barrier

Email [accessibility@{{domain}}](mailto:accessibility@{{domain}}) with the page and what happened, or
open an issue at https://github.com/CyberElias-TechPros/skills/issues. We aim to answer within 5
business days and to fix a blocking barrier before adding new features.

## How this page stays true

The automated checks are part of the test suite, so a regression fails CI rather than quietly shipping.
When the planner interface gets its axe pass, this page changes, not the tests.
