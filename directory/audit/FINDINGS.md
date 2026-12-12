# Findings — 267 repositories checked for hygiene, 27 agent-skill repositories scanned

*Run 2026-12-10. Method and limits: [README.md](README.md). Raw data: [results.csv](results.csv),
[scan-result.json](scan-result.json), [ruff.json](ruff.json), [hygiene.csv](hygiene.csv).*

## Headline

| Question | Answer |
|---|---|
| Repositories with a `SECURITY.md` | **141 of 267** (53%) |
| Repositories with a dependabot config | **105 of 267** (39%) |
| Repositories with GitHub Actions workflows | **252 of 267** (94%) |
| Repositories with a lockfile | **156 of 267** (58%) |
| Agent-skill repositories cloned and scanned | **27** — all twenty in Part III, plus the security, code-review and Semia audit tools |
| Lines scanned | **7,107,368** |
| Code-level high-severity leads | **14** |
| … that survived review as a real issue | **1** |
| Documentation-level high-severity leads (instructions an agent may follow) | **128** |
| Pattern hits that are security tooling or test fixtures | **751** |

The corpus is well-behaved at the top of the funnel and unguarded in the middle: almost everything ships CI, half ship a
security policy, and fewer than two in five ship dependency automation. Nothing in the 27 scanned repositories is
malicious or obfuscated.

## The one code-level finding that survived review

**`alirezarezvani/claude-skills` ships an example managed-settings file that pre-authorises the two riskiest agent
capabilities.**

`engineering/skills/coding-agent-rollout/assets/managed-settings.example.json` (and a duplicate under
`engineering/coding-agent-rollout/skills/…`) contains:

```json
"Bash(curl * | sh)",
"Read(//**/id_rsa*)",
```

These are permission grants, not exploits — the file documents how to pre-approve tools for a coding agent. But an
operator who copies the example as written hands an agent permission to pipe any download into a shell and to read any SSH
private key on the machine, with no prompt. A security-sensitive configuration example starts from the most permissive
setting available.

**Recommendation:** copy the structure, not the values. Grant `curl` per host or not at all; never grant `Read` over
`**/id_rsa*`.

## The thirteen leads that did not survive review

| Repository | Hit | Why it is benign |
|---|---|---|
| `coreyhaines31/marketingskills` | `scripts/check-hidden-content.mjs:19` pipe-to-shell | the script *is* a detector for pipe-to-shell and prompt injection |
| `github/awesome-copilot` | `.github/scripts/review/submission-gate.test.mjs:203` | test fixture for its own submission gate |
| `github/awesome-copilot` | `website/data/tools.yml:180,338`, `InstallCommandBar.tsx:14` | install commands displayed by a documentation site |
| `anthropics/skills` | `build-report-lite.mjs:28`, `runner-scaffold.mjs:112` | comments in code that deliberately refuses to follow a symlink to `~/.ssh/id_rsa` |
| `alirezarezvani/claude-skills` | `install-cron.sh:3,23` | comments explaining that the user copies a crontab line by hand |
| `proffesor-for-testing/agentic-qe` | `.devcontainer/install-tools.sh:497` | echoes an install command into a report file |
| `berabuddies/Semia` | `packages/semia-core/src/semia_core/pipeline.py:630` | a docstring listing the patterns it detects |

## The systemic pattern: 128 documentation-level highs

The risk in an agent skill is usually not a script — it is the instruction. Markdown hits by rule:

| Rule | Hits | What an agent is being told |
|---|---:|---|
| pipe a download into a shell | 52 | `curl … \| sh` as the standard install path |
| install persistence | 22 | crontab and LaunchAgents as part of setup |
| decode base64 and execute | 19 | mostly in security documentation, describing the technique |
| read cloud credentials | 14 | `.kube/config`, `.aws/credentials` in examples |
| touch SSH keys | 13 | `.ssh/id_rsa`, `authorized_keys` in setup guides |
| `rm -rf /` | 5 | destructive examples |
| read the OS keychain | 3 | credential-store troubleshooting |

None of these is a vulnerability. All of them are instructions a model will follow literally, in a directory of skills
whose stated purpose is to be followed. That is the finding worth carrying: **review the Markdown of a skill, not just its
scripts.**

## Medium-severity code patterns (619 hits, triaged)

| Rule | Hits | Reading |
|---|---:|---|
| `eval` / `exec` | 443 | concentrated in repositories that execute generated code by design (test harnesses, agent runners) |
| token reads | 125 | `GITHUB_TOKEN` and `gh auth token` in automation scripts |
| `shell=True` | 30 | mostly tooling that builds shell command lines |
| `.env` reads, `os.system`, `chmod 777` | 5 | isolated instances |

## Lint results, Python only

| Repository | `ruff --select S` | `E,F,W` | Note |
|---|---:|---:|---|
| `K-Dense-AI/scientific-agent-skills` | 4,015 | 9,405 | 3,698 are `assert`; 163 subprocess calls; **28 `exec()` builtins** |
| `wshobson/agents` | 1,230 | 883 | 1,201 are `assert`; one `hardcoded-bind-all-interfaces` |
| `alirezarezvani/claude-skills` | 349 | 29,078 | 85 subprocess, 24 hardcoded SQL strings, 21 non-crypto random |
| `Jeffallan/claude-skills` | 239 | 21 | 3 `shell=True` — review before installing |
| `github/awesome-copilot` | 106 | 5,662 | 26 hardcoded-password strings, almost certainly fixtures |
| `cloudflare/security-audit-skill` | 55 | 1,952 | subprocess and `assert`; the audit tooling itself, clean of injection sinks |
| `anthropics/skills` | 51 | 1,983 | clean relative to size |
| `petrkindlmann/qa-skills` | 49 | 481 | **1 `unsafe-yaml-load`** — the only `yaml.load` without a safe loader in the corpus |
| `obra/superpowers` | 39 | 11 | 38 `assert` |
| `berabuddies/Semia` | 17 | 14 | a scanner with test fixtures; expected |
| `Community-Access/accessibility-agents` | 4 | 26 | — |
| 15 others | 0–6 | 0–451 | no security-rule findings |

Full per-repository numbers: [results.csv](results.csv). Raw hits: [scan-result.json](scan-result.json).

## JavaScript and TypeScript: 5,387 files, 22,822 findings, none of them a backdoor

`eslint` 9 with `eslint-plugin-security`, flat config, over every `.js/.mjs/.cjs` file and, through
`@typescript-eslint/parser`, every `.ts/.tsx` file in the 27 scanned repositories: 1,758 JavaScript files and 3,629
TypeScript files.

| Rule | Findings | Reading |
|---|---:|---|
| `detect-object-injection` | 11,998 | noise-dominated by design — it fires on every `obj[key]`. Ignore unless the key is attacker-controlled. |
| `detect-non-literal-fs-filename` | 9,569 | file paths built at runtime; normal for CLI tooling, worth a look only where the path comes from user input |
| `detect-unsafe-regex` | 575 | **the category worth a follow-up**: ReDoS risk, worst in `github/awesome-copilot` and `proffesor-for-testing/agentic-qe`. Not exploitable on its own |
| `detect-non-literal-regexp` | 397 | regexes built from strings — same reading |
| `parse-error` | 102 | 36 are TypeScript the parser still rejects (decorators, generated files); the rest are JS with syntax the default parser cannot read. **A coverage gap, not a finding** |
| `detect-possible-timing-attacks` | 32 | all `=== true` comparisons on booleans; false positives |
| `detect-non-literal-require` | 14 | dynamic `require` in installers and CLI entry points; expected |
| `detect-bidi-characters` | 10 | **all ten are in test fixtures or in code that detects bidi characters in other content** — e.g. `cloudflare/security-audit-skill/gate.test.cjs` testing its own detector |
| `detect-child-process` | 9 | `child_process.exec()` with a non-literal argument: mostly `proffesor-for-testing/agentic-qe` (the same files mirrored across `.claude/`, `.kiro/` and `assets/`), 2 in `plugin87/ux-ui-agent-skills`, 1 in `obra/superpowers`. These are the JS hits most worth reading before installing a skill |

No trojan-source payload, no obfuscated loader, no unexpected network exfiltration in any of the 27.

## Dependency advisories: 1,295 production dependencies, zero known vulnerabilities

`npm audit --omit=dev` against every lockfile in the corpus. Six of the 27 repositories ship one:

| Repository | Production dependencies | Known advisories |
|---|---:|---:|
| `proffesor-for-testing/agentic-qe` | 787 | 0 |
| `github/awesome-copilot` | 235 | 0 |
| `Community-Access/accessibility-agents` | 179 | 0 |
| `petrkindlmann/qa-skills` | 60 | 0 |
| `plugin87/ux-ui-agent-skills` | 33 | 0 |
| `vercel-labs/agent-skills` | 1 | 0 |

**The zero is credible because the method was tested against a known-bad input:** a throwaway lockfile pinning
`lodash@4.17.15` and `minimist@1.2.0` returns 2 vulnerabilities (1 high, 1 critical) from the same command. Raw data in
[`advisories.json`](advisories.json).

**Python dependencies were not checked** — none of the 27 repositories ships a `requirements.txt`, and their `pyproject`
dependencies would need an advisory service this environment cannot reach.

## Tests and CI now guard the output

17 offline tests in [`../tests/test_integrity.py`](../tests/test_integrity.py) assert the properties the documents
claim: 20 slots per pack, no duplicate inside a pack, every slot verified and resolving, one verification date, no
formula cells in the CSV, the 15-field schema in order, evidence in every `security_assessment`, a `SKILL.md` count on
every agent-skill row, 53 roles and 1,060 assignments, no broken internal links, and no generator artefacts left in the
Markdown. They run in CI (`.github/workflows/validate.yml`) together with `py_compile` and
`scan.py directory --fail-on-high-code`.

## Two defects found in this directory's own code, and fixed

The audit was also run on this directory's own generator (1,403 lines of Python plus its Markdown): **0** code-level
pattern hits, and 8 low-severity `bandit` notes for `subprocess` use with an argument list — no `shell=True` anywhere. Two real defects came out of the review:

1. **CSV formula injection.** `verification.csv` carries descriptions fetched from GitHub. A description beginning with
   `=`, `+`, `-` or `@` would be interpreted as a formula when the file is opened in a spreadsheet. Fixed in `verify.py`
   by prefixing such values with `'`.
2. **Markdown table breakage.** Descriptions were inserted into domain tables without escaping `|`, so any description
   containing a pipe split its row into extra columns. Fixed in `build.py`.

Neither is a security incident. Both are the class of defect a review finds and a test does not, because the input is
third-party text.

## The router's own code, same treatment

`router/` (1,413 lines) and `tools/` (150 lines) — the CLI, the MCP server, the audit and the report generator — were
run through the same 18-rule scan: **0 hits at any severity**, and `scan.py --fail-on-high-code` exits 0, which is now a
CI step rather than a one-off.

Two properties matter more than a clean scan, and both are tested in `router/tests/`:

- **No network.** Every answer comes from the committed CSV files. The only process that touches the GitHub API is
  `directory/verify.py`, and it runs deliberately, not as a side effect of a query.
- **No fabricated result.** An empty result is returned as an empty result; `test_unknown_question_returns_nothing_rather_than_a_guess`
  fails the build if that ever changes. `doctor` fails if the packaged data drifts from the verified catalogue.

## What to do with this

- **Adopting a skill:** read its `SKILL.md` and `references/` for piped installs and credential paths *before* you read
  its scripts. The instructions are the attack surface.
- **Publishing a skill:** ship a `SECURITY.md` and a dependabot config. 126 of the 267 repositories here lack the first;
  162 lack the second.
- **Running skills regularly:** `audit/scan.py` is 18 rules and no dependencies. Point it at your skills directory before
  you install anything new.
