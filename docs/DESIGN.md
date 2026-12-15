# One shell, two deployments

AI Skills is one product with two surfaces: the **catalogue** (a static, offline-first PWA) and the
**planner** (a Python service with accounts and plans). They are deployed separately on purpose — the
catalogue must work with no server, no account and no network — but they are not two products. This
file is the contract between them, and `app/tests/test_one_shell.py` plus `planner/tests/test_shell.py`
enforce it.

## One identity

`identity.json` at the repository root is the only source for:

- the name (**AI Skills**) and the product name (**AI Skills Planner**);
- the tagline;
- the repository, security policy and documentation URLs;
- the catalogue navigation and the planner navigation;
- the footer groups: **Explore**, **Trust**, **Project** (and the planner group in the planner).

`tools/prerender.py` loads it for every generated page; the planner loads it at start-up and serves it
in `GET /api/config` as `shell`. Add a navigation item or a footer link there and both surfaces get it;
do not type the brand into a template.

## One navigation

| Surface | Items |
|---|---|
| Catalogue | Catalogue · Packs · Roles · Plan · About · FAQ · Privacy · Terms · Accessibility · Licences, then **AI Skills Planner** when configured |
| Planner | Plan · Skills · Pricing · Account, plus **Catalogue** when configured |

"Plan" in the catalogue is the 72-area planning framework; "AI Skills Planner" is the product that
writes a plan. They are deliberately not both called "Plan".

## One footer

Both surfaces end in the same four columns — **Explore**, **Trust**, **Project**, plus the planner —
with the same lockup, tagline and legal line:

> © 2026 CyberElias TechPros · Code MIT · Content CC BY 4.0

The catalogue's footer is authored once in `app/index.html`; every generated page inherits it. The
planner renders it from `shell.footer`, so a link cannot say one thing on one surface and another on
the other.

## One palette, one type system

The planner is the catalogue's **light theme**, not a separate design:

| Planner token | Catalogue token | Value |
|---|---|---|
| `--ink` | `--text` | `#0d1520` |
| `--ink-soft` | `--text-dim` | `#3d4a59` |
| `--ink-faint` | `--muted` | `#55616f` |
| `--paper` | `--bg` | `#f6f7f9` |
| `--card` | `--surface` | `#ffffff` |
| `--line` | `--border` | `#e0e6ee` |
| `--accent`, `--green` | `--teal` | `#0a7d57` |
| `--amber` | `--amber` | `#6b4700` |

Dark mode follows the same mapping against the catalogue's default theme. The planner keeps the serif
for headings and a wider measure because it is a reading surface; that is a deliberate difference in
typography, not in palette. The test fails if a mapped value drifts.

## Connecting the two deployments

Nothing is invented: a link to a planner that does not exist is worse than no link.

| Where | Setting | Effect |
|---|---|---|
| Catalogue build | `site.config.json` → `"plannerUrl": "https://planner.example"` | Adds **AI Skills Planner** to the navigation and reveals the Planner footer column |
| Planner service | `PLANNER_CATALOGUE_URL=https://catalogue.example` | Adds **Catalogue** to the header and points the Catalogue and Trust footer columns at the catalogue |

With either unset, the surface links to the source repository instead, and says so. Set both when both
are live; `docs/DEPLOY.md` has the steps.

## What stays separate, and why

- **The catalogue has no accounts, no analytics and no network calls.** Merging the planner into it
  would end that guarantee.
- **The planner needs a server, a database and secrets.** It cannot be a static page.
- **The Android shell wraps the catalogue**, not the planner; payments stay web-only.

One shell is about what a person sees — the brand, the navigation, the footer, the palette and the
links between the surfaces — not about forcing two architectures into one process.

## Verify it

```console
python3 -m unittest app.tests.test_one_shell       # 10 tests: identity, nav, footer, palette
python3 -m unittest planner.tests.test_shell       # 4 tests: shared shell from /api/config
python3 tools/build_app.py --check                 # generated pages carry the same shell
```
