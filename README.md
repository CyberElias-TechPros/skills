# AI Skills

**AI Skills — a dated answer to "which repository should I actually open?"** — as a plugin your agent
can install, an MCP server it can query mid-task, and a catalogue you can read.

Most "awesome" lists are unranked, undated and unlinted. This one is 267 repositories, twenty per
capability domain, each row checked against the GitHub API on **2026-12-10** for licence, last push
and archived status, with the misses named instead of padded. Around it: a 72-area planning system that turns an idea into
a plan, 53 professional roles, and a static security pass whose limits are written down.

```console
$ skillrouter ask "load testing a checkout flow" -n 3 --licence permissive
1. gatling/gatling          Apache-2.0 · active · verified 2026-12-10
2. apache/jmeter            Apache-2.0 · active
3. locustio/locust          MIT · active
```

## Install

**As a Claude Code plugin** — thirteen capability skills, each ending in a dated pack of twenty
repositories:

```console
/plugin marketplace add CyberElias-TechPros/skills
/plugin install skills-directory
```

**As an MCP server** — so an agent asks instead of guessing a library. Standard library only, no
network, no keys:

```json
{"mcpServers": {"skillrouter": {
  "command": "python3", "args": ["-m", "router.mcp_server"],
  "cwd": "/absolute/path/to/this/repo"}}}
```

**As a package** — `pip install .` gives you `skillrouter` and `skillrouter-mcp`. Or no install at
all: `./bin/skillrouter ask "wcag audit for procurement"`.

**As a skill generator** — answer three questions (where you are starting, what the learning is for,
how many hours a week you actually have) and get a path, not a reading list:

```console
$ python3 -m planner skills --background non-technical --goal automate --hours 6
# A path to automate work, from a non-technical start
23 weeks at 6 hours a week · about 138 hours total · mostly Python · atlas verified 2026-12-11
## Foundations — 4 week(s), 24 hours
### Workflow automation (24h)
- [n8n-io/n8n](https://github.com/n8n-io/n8n) — NOASSERTION, TypeScript, 213829 stars
...
## What to skip for now
Geospatial data (32h) — worth 32 hours, but it does not move an automate goal from a non-technical start
```

The atlas behind it is 50 skills and 463 repositories, every one verified against the GitHub API on
the day the CSV was written: it exists, it is not archived, and the licence is the one GitHub
reports. The generator is deterministic — no model, no key, nothing stored — and it is also wired
into the product: `#/skills` in the browser UI, `GET /api/skills`, `POST /api/skills/plan`, and a
"What to learn to build this" card on every saved plan (`GET /api/versions/<id>/skills`), ranked by
how many of *that plan's* required areas each skill serves.

Three honesty rules, and tests that hold them:

- **A short skill says so.** 27 of the 50 have fewer than ten live repositories. The CSV lists what
  exists and the UI says "short of ten", rather than padding the list with abandoned repos.
- **A path fits the diary.** The budget is real: hours are summed, prerequisites are learned first,
  and the weeks come from the hours per week you gave. A 10-hour-a-week job path is 34 weeks, not a
  wish list of six courses.
- **A listing is not an endorsement.** Nothing in the atlas was run or audited; the licence shown is
  GitHub's `spdxId`, including `NOASSERTION` where GitHub could not tell.

→ Method, ranking and limits: [`planner/README.md#skills`](planner/README.md#skills).

**As an app planner** — an idea in, a whole plan out. One sentence about the app and you get the
profile, the areas that apply, the evidence each needs, the gates, the roles, the risks and the
questions nobody has answered:

```console
$ python3 -m planner "a marketplace where farmers sell produce to restaurants, with delivery and payments"
Archetype: Two-sided marketplace (close call)
Profile:   C3 · A2 · P5
Scope:     65 required, 7 conditional, 0 deferred
...
$ python3 -m planner serve --port 8090        # the same thing in a browser
```

**As an AI app planner** — describe the app you want to build and get the whole plan back: the model
writes the use cases, scenarios, flows, business model, logic, data, screens, risks, delivery and
metrics, inside the engine's frame, and never invents a fact the plan did not establish. Run
`python3 -m planner serve`, open `:8090`, make an account, and you get three AI plans free and
unlimited framework drafts. Accounts, saved versions, diffs, a review register and paid plans live in
the same process. A key is optional: point it at a local keyless gateway (FreeLLMAPI, LiteLLM,
Ollama) with `PLANNER_AI_BASE_URL` and a list of models, and `python3 -m planner ai --probe` tells you
which of them answer. **Payments are web-only**: Stripe Checkout on the web, never inside the
installed app and never through a store. Shared review links expire on their own and can be closed
without losing what was signed; an account can download everything it put in and delete itself,
password in hand. Without a model key it still plans; it says the sections are
a framework draft instead of pretending.

→ How it reasons, what the model may write, and what it refuses to invent:
[`planner/README.md`](planner/README.md).

**As an Android app** — the same catalogue offline on a phone: search, the 14 packs, 53 roles, the
72-area plan with progress, and the capability audit. A PWA you can install from the browser, and a
Capacitor project that builds a real APK. Download the APK from the
[latest release](https://github.com/CyberElias-TechPros/skills/releases/latest), or see [`app/README.md`](app/README.md) to build one.

→ Full usage, ranking method and limits: [`router/README.md`](router/README.md).

## Where to read what

Six READMEs, one per part, plus the operational notes that do not belong in a feature list:
[`docs/README.md`](docs/README.md).

## What is in here

| Path | What it is |
|---|---|
| [`planner/`](planner/README.md) | The app planner: idea → plan, with a CLI, an HTTP API, a browser UI and an MCP tool |
| [`app/`](app/README.md) | The Android app and PWA: offline search, packs, roles, the 72-area plan, the audit |
| [`router/`](router/README.md) | `skillrouter` — CLI + MCP server over the catalogue: ask, role, pack, audit, report, doctor |
| [`plugin/`](plugin/README.md) | The installable skill pack: 13 skills + `/skills-directory:ask`, generated and checked in CI |
| [`directory/`](directory/README.md) | The catalogue: 13 packs × 20 rows + 20 agent skills, 53 roles, 1,060 assignments, verification pipeline, security audit |
| [`app-planning/`](app-planning/SKILL.md) | The App Planning Master System: 72 areas, profiling for 85 archetypes, assessment instrument, stage gates, registers, checklists, 53 roles, standards, instruments |
| [`skills/`](skills/README.md) | 13 master domain skills, synthesised from 103 vendored source skills |
| [`sources/`](sources/registry.csv) · [`THIRD-PARTY-NOTICES.md`](THIRD-PARTY-NOTICES.md) | Provenance and licensing for every copied file |
| [`docs/`](docs/README.md) | Which README to read for which question, and the operational limits |
| [`SECURITY.md`](SECURITY.md) | What is in scope here, what is not, and how to report a problem |

## Why this and not a list

Three things that are expensive to fake, and are checked by the test suite on every push:

1. **The date travels with the claim.** Every pack skill, report and CLI answer carries the
   verification date. `skillrouter report` diffs today's facts against the last snapshot, so drift —
   archived projects, licence changes, stall-outs — is visible instead of accumulating.
2. **Gaps are named.** Each pack states where it is short. Where a licence is `NOASSERTION` or absent,
   the row says so rather than implying permission.
3. **The audit says what it did not do.** `directory/audit/FINDINGS.md` reports 7.1M lines scanned
   across 27 repositories, 22,822 ESLint findings and 1,295 production dependencies with zero known
   advisories — and states plainly that *existence evidence is not safety evidence*, and that Python
   advisories could not be checked offline.

## Regenerate and verify

```console
cd directory && python3 verify.py && python3 build.py   # needs gh auth: hits the GitHub API
cd .. && python3 -m router.sync_data                     # copy into the package
python3 tools/build_plugin.py                            # rebuild plugin skills
./bin/skillrouter report --write                         # dated report + snapshot
python3 tools/build_ai_skills.py                         # re-verify the 50-skill atlas (needs gh auth)
python3 tools/build_ai_skills.py --check                 # offline: the CSV matches its source
python3 tools/e2e.py --base http://127.0.0.1:8090       # one real run: account → plan → share → delete
```

```console
python3 -m unittest discover -s directory/tests    # 17 tests: counts, links, CSV safety
python3 -m unittest discover -s router/tests       # 36 tests: determinism, MCP, plugin freshness
python3 -m unittest discover -s planner/tests -t . # 257 tests: engine, review, exports, gates, API, share, teams, recovery, atlas, storage
python3 -m unittest discover -s app/tests -t .     #  37 tests: bundle, headers, pre-render, legal pages
cd app && npm test                                 # ranking parity + the jsdom UI checks
```

Lint and types run too — `./bin/lint` (`ruff check .` and `mypy`) is the same command CI uses.

CI runs every suite, checks the generated artefacts are current, fails on a high-severity
pattern in this repository's own code, and builds the Android APK: [`.github/workflows/validate.yml`](.github/workflows/validate.yml).
A second workflow re-runs the whole verification **monthly** (the catalogue's claim is at most 45
days old) and opens a pull request with the diff: [`.github/workflows/refresh.yml`](.github/workflows/refresh.yml). The loop is scheduled rather
than promised.

## Licence

- **Code** (`router/`, `tools/`, `bin/`, scripts) — MIT, see [`LICENSE`](LICENSE).
- **Documents, skills and catalogue data** — CC BY 4.0, see [`LICENSE-docs`](LICENSE-docs).
- **Third-party** — the 103 vendored source skills keep their MIT licences, and every linked
  repository keeps its own; see [`THIRD-PARTY-NOTICES.md`](THIRD-PARTY-NOTICES.md).

If you reuse the catalogue, keep the date and the qualification with it. A copy without them is a
copy that will quietly become wrong.

## Scope, plainly

This is a **discovery and planning** repository. It does not install anything, it does not vouch for
the security of anything it links to, and its privacy content is engineering guidance, not legal
advice — it names GDPR and the Nigeria Data Protection Act 2023 as the regimes it reasons about, but
a lawyer decides what applies to you.
