# Security policy

## What this repository is

A planning system, a corpus of copied skill text, and a generated catalogue of links to other people's
repositories. Two of those three things can hurt you if you use them without thinking.

| Part | What it contains | Trust it how |
|---|---|---|
| `app-planning/` | Documents and templates | Prose. Read it and disagree with it. |
| `skills/` | 103 skill files copied verbatim from 15 MIT-licensed sources | Third-party text. Provenance in `sources/registry.csv`; the copyright notices are in `THIRD-PARTY-NOTICES.md`. The copy is faithful, not vetted. |
| `directory/` | Links, metadata and generated catalogues | A listing is not an endorsement. No repository in it was executed. See `directory/audit/FINDINGS.md` for what was and was not checked. |
| `router/` | A CLI and an MCP server over that catalogue | Reads the committed CSV files, prints text. No network calls, no writes except `report --write` into its own data directory. |
| `plugin/` | Generated skill text | The same prose as `skills/`, with a dated table appended. Installing it gives an agent instructions, not code execution. |
| `app/` | An offline Android app and PWA over the catalogue | No network calls, no accounts, no analytics. Data is the committed bundle; user state is `localStorage`. Links open in the browser. |

## Reporting a vulnerability

Open a private security advisory on this repository (Security → Advisories → New draft advisory). Do not open a
public issue for anything exploitable.

Please include: the file or script, what it does that it should not, and the smallest reproduction you have.

Useful to know before you report:

- **A defect in a catalogued repository is not a defect here.** Report it upstream. If the repository is malicious or
  has been compromised, tell us too — removing a row is our job.
- **A skill copied into `skills/` is quoted source.** If the upstream project fixes something, tell us and we will
  re-sync or remove the copy.
- **The generator scripts** (`directory/*.py`, `directory/audit/*.py`) run with your `gh` credentials and write files
  into the working directory. That is their whole job, so a bug there is in scope: injection, path traversal,
  formula injection in CSV, or output that misrepresents what was verified.

## What we already know, and have written down

- No repository in the directory was installed or executed; findings are static, from source.
- 240 of the 267 repositories were not code-scanned — only four hygiene facts each.
- `directory/audit/scan.py` is a blunt 18-rule scanner. Every hit is a lead, not a verdict; false positives are
  documented in `directory/audit/FINDINGS.md`.
- Two defects in this repository's own generator were found by that audit and fixed in `53275b0`: CSV formula
  injection in `verification.csv`, and unescaped pipes breaking Markdown tables.

## Scope

In scope: the generator scripts, `router/`, `app/`, the CI workflows, anything that could make a published claim false. In the app, the sharp edges are HTML injection through catalogue text (every rendered string is escaped) and the service worker's cache scope. For the
router specifically: a path or CSV-injection bug, a tool call that reaches the network, or a ranking that silently
misrepresents a row's licence, date or maintenance state.

Out of scope: the security of third-party repositories listed in the directory; the legal sufficiency of anything in
`app-planning/`; and the accuracy of licence data, which is read from the GitHub API and can be wrong.
