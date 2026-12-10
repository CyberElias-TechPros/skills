# skillrouter

Ask a question about software work, get back the two to five repositories worth opening —
with licence, maintenance state and the date they were last verified.

It is a router over a **267-repository catalogue** that is re-checked against the GitHub API on a
schedule, not a search engine over the internet. When it has no answer it says so, because
"nothing in 267 curated rows matches" is information you can act on and a plausible guess is not.

```console
$ ./bin/skillrouter ask "load testing a checkout flow" -n 3 --licence permissive
3 answer(s) for “load testing a checkout flow” — catalogue verified 2026-12-10

1. gatling/gatling  ([Testing and QA] Testing / evaluation tool · Q3 · Apache-2.0 · active)
   https://github.com/gatling/gatling
   because: pack QA matches your wording; domain: testing; description: load, testing
2. apache/jmeter  ...
3. locustio/locust  ...
```

## Three ways to use it

### 1. As an MCP server (for a coding agent)

The intended use: an agent is mid-task, does not know the maintained way to do something, and asks
instead of inventing a library. Stdio, no dependencies, no network.

```json
{
  "mcpServers": {
    "skillrouter": {
      "command": "python3",
      "args": ["-m", "router.mcp_server"],
      "cwd": "/absolute/path/to/this/repo"
    }
  }
}
```

Tools exposed: `search_repositories`, `role_pack`, `capability_audit`, `catalogue_status`.

### 2. As a plugin (for Claude Code and compatible clients)

```console
/plugin marketplace add CyberElias-TechPros/skills
/plugin install skills-directory
```

That installs thirteen capability skills — discovery, UX, accessibility, frontend, backend, data,
AI/ML, security, privacy, testing, delivery, growth, support — each ending in a dated table of twenty
repositories. `/skills-directory:ask` wraps the same search. See [`plugin/`](../plugin/).

A plugin alone would be a static document. Paired with the MCP server it becomes a live lookup:
the skill tells the agent how to think about the domain, the router tells it which repository to read.

### 3. As a command line

No install needed, from a clone:

```console
./bin/skillrouter doctor
./bin/skillrouter ask "wcag evidence for a procurement audit"
./bin/skillrouter role C9 --adjacent
./bin/skillrouter pack PRIV
./bin/skillrouter packs
./bin/skillrouter roles
```

Or install it as a package (Python 3.9+, standard library only):

```console
pip install .
skillrouter ask "kubernetes rollout strategy" --json
```

## The commands that are not search

### `audit` — capability coverage for a scope

Point it at the roles on your team, or at area IDs from the 72-area planning master, and it tells
you which of the thirteen capability domains are engaged and which have nobody accountable.

```console
$ ./bin/skillrouter audit --roles A2,C9,L1 --areas S1
# Capability coverage audit
*Scope: 3 role(s) and 1 area(s) · 4 role(s) engaged · catalogue verified 2026-12-10*
**5 of 13 domains engaged, 8 uncovered.**
```

A gap is not automatically a defect — a single-screen internal tool does not need a localisation
specialist — but it should be a written decision rather than a default. The report names the roles
that *would* own each gap and the repositories that would open it.

### `report` — the state of the corpus, with drift

```console
$ ./bin/skillrouter report --write
wrote /…/directory/reports/2026-12-10.md
```

Writes a dated report and a snapshot next to the catalogue. Run it after the next verification and
the drift section tells you what was added, removed, newly archived, re-licensed, or had a star
movement — the difference between a curated list and a maintained one. The first edition says
plainly that it is a baseline and cannot diff yet.

### `doctor` — is the data intact

```console
$ ./bin/skillrouter doctor
data: /…/directory
rows: 280  unique: 267
packs: 14  roles: 53  assignments: 1060
verified: 2026-12-10
status: ok
```

Fails if the packaged copy has drifted from `directory/`, if a row has no verification record, or
if the counts no longer match what the documentation claims.

## How the ranking works, and what it cannot do

Scoring is a handful of inspectable signals — pack alias, repository name, domain, description —
weighted by inverse document frequency so that a rare word ("load") outranks a word that appears in
a whole pack's name ("testing"). Quality, maintenance state and archive status then adjust the total.
Every hit prints why it matched. There is no embedding model, no network call, no hidden reranker:
if a result looks wrong, the reason is visible and the fix is a two-line change in
[`search.py`](search.py).

What it will not do:

- **Know about anything outside the 267 rows.** New libraries are invisible until the catalogue is
  re-verified.
- **Judge safety.** Nothing in the catalogue was executed against your code; `directory/audit/`
  contains the static pass and its stated limits.
- **Decide your licence risk.** The `licence` column is what GitHub's API reported. 37 rows report
  `NOASSERTION` and 9 report no licence at all; neither is permission.

## Layout

| Path | What it is |
|---|---|
| `data.py` | Loads `registry.csv`, `verification.csv`, roles and the assignment matrix |
| `search.py` | Ranking, aliases, and the text renderer |
| `audit.py` | Coverage report over the 72 areas and 53 roles |
| `report.py` | Snapshots, drift, and the dated report |
| `mcp_server.py` | JSON-RPC over stdio, four tools |
| `cli.py` | Argument parsing and human output |
| `sync_data.py` | Copies the live catalogue into the package for offline installs |
| `data/` | The packaged copy — checked into git so `pip install` works with no network |
| `tests/` | 30 offline tests: counts, determinism, empty results, MCP handshake, plugin freshness |

```console
python3 -m unittest discover -s router/tests
```

## Refreshing the catalogue

```console
cd directory && python3 verify.py && python3 build.py   # needs gh auth, hits the GitHub API
cd .. && python3 -m router.sync_data                     # copy into router/data
python3 tools/build_plugin.py                            # regenerate plugin skills
./bin/skillrouter report --write                         # dated report + snapshot
```

Then commit. CI fails if any of the generated artefacts is stale.

This loop is scheduled, not aspirational: [`.github/workflows/refresh.yml`](../.github/workflows/refresh.yml)
re-runs the whole pipeline quarterly and opens a pull request with the diff — what was added, removed,
newly archived, re-licensed or stalled. It never merges its own work.
