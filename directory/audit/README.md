# How this audit was run

Three passes, all reproducible, none of them a substitute for a human review of a specific
repository you intend to install.

| Pass | Scope | Method | Output |
|---|---|---|---|
| Repository hygiene | all 267 repositories | GitHub contents API: `SECURITY.md`, dependabot config, CI workflow count, lockfile | [`hygiene.csv`](hygiene.csv) |
| Static risk scan | 25 agent-skill repositories, 6.97M lines | pattern rules over `.sh/.py/.js/.ts/.yml/.json/.md`, offline | [`scan-result.json`](scan-result.json), [`results.csv`](results.csv) |
| Lint and security lint | the same 25, Python only | `ruff check --select S` (flake8-bandit rules) and `--select E,F,W` | [`ruff.json`](ruff.json) |

The method follows [`cloudflare/security-audit-skill`](https://github.com/cloudflare/security-audit-skill) as far as an
offline, single-agent run allows: reconnaissance, source-first evidence, and a finding only where a principal, a resource
and a security outcome can be named. That skill's own advisor was run against the directory's generator scripts
(`node advise.cjs --repo directory`) and it reported 1 unit, 6 files, 9 routes, no session or token code, no security
dependencies — which matches what the review found.

## Reproduce it

```bash
python3 audit/hygiene.py                       # 267 repos, ~40 s, needs gh auth
git clone --depth 1 https://github.com/<owner>/<repo> /tmp/skillsrc/<owner>__<repo>
python3 audit/scan.py /tmp/skillsrc/*          # writes scan-result.json
ruff check <checkout> --select S --statistics  # writes nothing; save the counts to ruff.json
python3 audit/report.py                        # writes results.csv
```

## What the pattern scan does, and why it is blunt

Eighteen rules, in `scan.py`, each with a severity: pipe-to-shell, base64-and-execute, `rm -rf /`, SSH key access, cloud
credential paths, keychain access, persistence hooks, TLS verification off, `.env` reads, token reads, `shell=True`,
`os.system`, `eval`/`exec`, world-writable `chmod`, `sudo`, history or hook bypass, child processes, outbound POSTs.

Every hit is classified before it counts:

| Class | Test | Meaning |
|---|---|---|
| `detector` | the line defines a pattern, or the file name is a scanner, linter or allowlist | the repository is looking *for* the pattern — usually a good sign |
| `test-fixture` | path contains `tests/`, `spec/`, `fixtures/` or ends `.test.` / `.spec.` | the pattern is test data |
| `instruction` | the file is Markdown | prose an agent may *follow* — a real risk surface for a skill |
| `executes` | none of the above | code that would actually run it |

That classification is mechanical and written down so a reader can disagree with a row rather than having to trust a
score. It is also why the headline number (12 code-level highs across 25 repositories) is small: most of what a naive
grep finds in this corpus is security tooling doing its job.

## What this audit does **not** do

- **No execution.** Nothing was installed or run. A finding here is a lead from source, not a reproduction.
- **No dependency advisories.** No OSV or `npm audit` pass: that needs network access to advisory services this
  environment does not have. Lockfile presence is recorded; whether those locks are clean is not.
- **No JavaScript or TypeScript security lint.** The `S` rules cover Python. Twenty of these repositories are mostly
  JavaScript; their JS was pattern-scanned only.
- **No judgement about intent.** A skill that installs a cron entry is doing what it says. The question the audit
  answers is "what does this touch", not "should it".
- **No coverage of the other 242 repositories**, beyond the four hygiene facts. Scanning 6.97M lines took 100 seconds;
  scanning kubernetes or tensorflow with the same rules would add noise, not signal.
