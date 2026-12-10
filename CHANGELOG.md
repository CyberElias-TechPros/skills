# Changelog

Dated, because the catalogue's value is that its claims carry a date. Versions follow
[semantic versioning](https://semver.org/) for the tooling; the catalogue itself is re-verified
rather than versioned.

## 1.0.0 — 2026-12-10

First public release. The catalogue rows were verified against the GitHub API on this date; every
skill, report and CLI answer states it.

### Added

- **`skillrouter`** — CLI (`ask`, `role`, `pack`, `packs`, `roles`, `audit`, `report`, `doctor`) and
  an MCP server (`search_repositories`, `role_pack`, `capability_audit`, `catalogue_status`) over the
  catalogue. Standard library only; no network calls.
- **Capability coverage audit** — a scope of areas or roles mapped onto 13 capability domains, with
  the uncovered domains named and the roles that would own them.
- **Dated ecosystem report** — `skillrouter report --write` writes `directory/reports/<date>.md` and a
  snapshot; later runs show drift (added, removed, newly archived, re-licensed, star movement).
- **Installable plugin** — 13 generated skills, each ending in a dated twenty-repository pack, plus
  `/skills-directory:ask`; `.claude-plugin/marketplace.json` for `/plugin marketplace add`.
- **`pip install .`** — packages the catalogue data so the router works offline from anywhere.
- **Licensing** — MIT for code (`LICENSE`), CC BY 4.0 for documents, skills and catalogue data
  (`LICENSE-docs`); third-party terms unchanged in `THIRD-PARTY-NOTICES.md`.
- **30 router tests**, plus CI checks that packaged data, plugin skills and manifests are current.
- **A scheduled verification loop** — `.github/workflows/refresh.yml` re-reads the GitHub API
  quarterly, regenerates every artefact, and opens a pull request with the drift for a human to
  accept or reject.

### Changed

- `directory/build.py` now derives the route count for `directory/README.md` from `ROUTES` (was a
  hardcoded 35 against 38 actual routes).
- `directory/README.md` points at the router; `app-planning/INSTRUMENTS.md` documents the audit as an
  instrument; `SECURITY.md` covers `router/` and `plugin/`.

### Known limits, unchanged by this release

- 240 of 267 repositories have had no code scan. Nothing in the directory was executed.
- Python dependency advisories could not be checked offline; the zero-vulnerability result covers
  1,295 npm production dependencies across six lockfiles only.
- Licence data is what the GitHub API reports: 37 rows `NOASSERTION`, 9 with no licence detected.
- The router knows 267 repositories. New libraries are invisible until the catalogue is re-verified.
