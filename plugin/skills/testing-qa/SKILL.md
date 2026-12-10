---
name: testing-qa
description: Use when planning, writing or reviewing tests — risk-based strategy, unit/integration/E2E balance, Playwright and Cypress patterns, exploratory testing charters and release evidence. Synthesised from seven agent skills on QA, test automation and end-to-end testing.
license: CC-BY-4.0
version: "1.0.0"
---

# Testing and QA — master skill

Testing is an economic decision: you cannot test everything, so you test where failure would hurt and
where the test will keep paying for itself.

## When to use this

- Planning quality work for a release or a new area.
- Choosing what to automate and what to test by hand.
- A suite is slow, flaky or green while bugs escape.

## Risk-based strategy

| Risk | Depth | Method |
| --- | --- | --- |
| Money, identity, data loss | Exhaustive | Automated E2E + manual + adversarial |
| Core action a user repeats | High | E2E on the critical path |
| Business rules and state machines | High | Unit and property-based tests |
| Integrations and contracts | Medium | Contract tests + sandbox |
| Presentation and copy | Low | Visual review, screenshots |
| Rare admin paths | Low | Manual charter before release |

Rule of thumb: **few E2E, many unit, contract tests for every boundary, and human judgement for what
cannot be asserted.**

## The pyramid, priced honestly

- **Unit**: fast, cheap, fragile only if over-mocked. Test behaviour, not implementation.
- **Integration**: catch what mocks lie about — real database, real queue, real HTTP where feasible.
- **E2E**: only the critical paths (signup, core action, pay, cancel, export, delete). Each one is a
  maintenance cost forever.
- **Contract**: for every service boundary and third-party integration; catches the drift E2E misses.
- **Exploratory**: finds the bugs the scripted suite was never told to look for.

## Writing tests that survive

- One reason to fail per test; name it for the behaviour, not the function.
- Arrange–act–assert, with explicit data factories; no shared mutable fixtures.
- Assert on observable outcomes and error codes, not internal calls.
- Deterministic time, ids and randomness; no `sleep` for synchronisation — wait for conditions.
- **Quarantine flaky tests** with an owner and a date; a suite people ignore is worse than no suite.
- Delete tests that no longer earn their runtime; coverage is a diagnostic, not a target.

## Playwright / Cypress practice

- Use role and label selectors (`getByRole`) — they survive redesigns and double as accessibility
  checks.
- One login per role via storage state; do not log in through the UI in every test.
- Seed data through the API or a fixture, not by clicking; keep tests independent.
- Assert on user-visible outcomes, then on network calls where the outcome is invisible.
- Run in CI against a preview environment per pull request; capture trace, video and screenshot on
  failure.
- Parallelise by shard; keep the critical-path suite under ten minutes.
- Never test third-party services live in the release gate; stub at the boundary and test the real
  service separately on a schedule.

## Exploratory testing

- Write a **charter** per session: area, risk, duration, what would count as a finding.
- Timebox 45–90 minutes; take notes as you go; capture evidence immediately.
- Vary conditions deliberately: slow network, offline, double-submit, back button, expired session,
  wrong role, huge input, empty input, emoji and RTL text.
- Log findings as reproducible reports: what you did, what you expected, what happened, evidence,
  severity, environment.

## Release evidence

- [ ] Critical paths green on the release commit
- [ ] No open critical or high defect on a critical path
- [ ] New area has at least one exploratory charter completed
- [ ] Device and browser matrix covered for the changed surface
- [ ] Accessibility pass on new screens
- [ ] Performance budget checked on the changed surface
- [ ] Test data contains no production personal data
- [ ] Rollback verified for the change
- [ ] Sign-off by someone who did not build it

## Anti-patterns

- Testing the happy path and calling it coverage.
- E2E for everything, then a suite nobody waits for.
- Mocks that make integration bugs invisible.
- Bugs closed as "cannot reproduce" without a charter.
- Production data in staging.
- Coverage percentage quoted as quality.

## What the merge took from where

- **Test mastery, Playwright and E2E patterns** — Jeffallan.
- **E2E testing patterns** — wshobson/agents.
- **Exploratory testing and Cypress automation** — Petr Kindlmann's qa-skills.
- **Senior QA practice** — Alireza Rezvani.
- **Playwright in accessibility workflows** — Community-Access.
- **Added here** — the risk-to-depth table, the flake quarantine rule, and the release-evidence
  checklist.

## Sources

| Source repository | Original skill | Stars | Licence | Vendored copy |
| --- | --- | --- | --- | --- |
| [wshobson/agents](https://github.com/wshobson/agents) | `plugins/developer-essentials/skills/e2e-testing-patterns/SKILL.md` | 43392 | MIT | `sources/wshobson--plugins-developer-essentials-e2e-testing-patterns.md` |
| [alirezarezvani/claude-skills](https://github.com/alirezarezvani/claude-skills) | `engineering-team/skills/senior-qa/SKILL.md` | 31112 | MIT | `sources/alirezarezvani--engineering-team-senior-qa.md` |
| [Jeffallan/claude-skills](https://github.com/Jeffallan/claude-skills) | `plugin/skills/test-master/SKILL.md` | 12643 | MIT | `sources/jeffallan--plugin-test-master.md` |
| [Jeffallan/claude-skills](https://github.com/Jeffallan/claude-skills) | `plugin/skills/playwright-expert/SKILL.md` | 12643 | MIT | `sources/jeffallan--plugin-playwright-expert.md` |
| [Community-Access/accessibility-agents](https://github.com/Community-Access/accessibility-agents) | `skills/kb-playwright-testing/SKILL.md` | 470 | MIT | `sources/community-access--kb-playwright-testing.md` |
| [petrkindlmann/qa-skills](https://github.com/petrkindlmann/qa-skills) | `skills/exploratory-testing/SKILL.md` | 341 | MIT | `sources/petrkindlmann--exploratory-testing.md` |
| [petrkindlmann/qa-skills](https://github.com/petrkindlmann/qa-skills) | `skills/cypress-automation/SKILL.md` | 341 | MIT | `sources/petrkindlmann--cypress-automation.md` |

All sources are MIT licensed; full text and copyright notices in [`/THIRD-PARTY-NOTICES.md`](../../THIRD-PARTY-NOTICES.md).

---

## Repository pack (QA-20) — verified 2026-12-10

Twenty links, chosen by hand and checked on the date above. They are pointers, not endorsements: nothing here was executed, and no licence assumption is safe until you read the repository's own file.

| # | Repository | What it is | Licence | State |
|---|---|---|---|---|
| 1 | [playwright](https://github.com/microsoft/playwright) | Testing / evaluation tool | Apache-2.0 | active |
| 2 | [vitest](https://github.com/vitest-dev/vitest) | Testing / evaluation tool | MIT | active |
| 3 | [react-testing-library](https://github.com/testing-library/react-testing-library) | Testing / evaluation tool | MIT | active |
| 4 | [k6](https://github.com/grafana/k6) | Testing / evaluation tool | AGPL-3.0 | active |
| 5 | [pact](https://github.com/pact-foundation/pact) | Testing / evaluation tool | MIT | active |
| 6 | [storybook](https://github.com/storybookjs/storybook) | Testing / evaluation tool | MIT | active |
| 7 | [cypress](https://github.com/cypress-io/cypress) | Testing / evaluation tool | MIT | active |
| 8 | [jest](https://github.com/jestjs/jest) | Testing / evaluation tool | MIT | active |
| 9 | [locust](https://github.com/locustio/locust) | Testing / evaluation tool | MIT | active |
| 10 | [faker](https://github.com/faker-js/faker) | Testing / evaluation tool | NOASSERTION | active |
| 11 | [jmeter](https://github.com/apache/jmeter) | Testing / evaluation tool | Apache-2.0 | active |
| 12 | [gatling](https://github.com/gatling/gatling) | Testing / evaluation tool | Apache-2.0 | active |
| 13 | [allure2](https://github.com/allure-framework/allure2) | Testing / evaluation tool | Apache-2.0 | active |
| 14 | [schemathesis](https://github.com/schemathesis/schemathesis) | Testing / evaluation tool | MIT | active |
| 15 | [code-review-skill](https://github.com/awesome-skills/code-review-skill) | Agent skill | MIT | active |
| 16 | [reportportal](https://github.com/reportportal/reportportal) | Testing / evaluation tool | Apache-2.0 | active |
| 17 | [hypothesis](https://github.com/HypothesisWorks/hypothesis) | Testing / evaluation tool | NOASSERTION | active |
| 18 | [mutmut](https://github.com/boxed/mutmut) | Testing / evaluation tool | BSD-3-Clause | active |
| 19 | [percy-cypress](https://github.com/percy/percy-cypress) | Testing / evaluation tool | MIT | active |
| 20 | [chromatic-cli](https://github.com/chromaui/chromatic-cli) | Testing / evaluation tool | MIT | active |

Roles that draw on this pack: `C3` `C10` `L6` `L7` `H2` `H3` `H4`.

Ask the whole directory with `skillrouter ask "…"`, or call the `search_repositories` MCP tool.
