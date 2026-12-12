---
name: data-and-analytics
description: Use when designing measurement — event taxonomy, KPI and dashboard design, product analytics, attribution, data visualisation accessibility and observability. Synthesised from eight agent skills on analytics, dashboards and product measurement.
license: CC-BY-4.0
version: "1.0.0"
---

# Data and analytics — master skill

Measurement exists to change decisions. A dashboard nobody acts on is a liability: it costs money,
creates arguments and gives false confidence.

## When to use this

- Before launch, when instrumentation must exist before traffic does.
- When two numbers disagree, or a metric is being gamed.
- When designing a dashboard, a KPI set or an experiment.

## Event taxonomy

- **One naming convention**, enforced: `object_action` (`invoice_sent`, not `sentInvoice`).
- Every event carries: who (id, role, tenant), what (object id, properties), where (surface,
  version), when (server timestamp), and how (source, experiment variant).
- **Server-side events are the source of truth** for anything financial or consequential; client
  events explain intent.
- **No PII in event properties.** Hash or omit.
- Version the taxonomy; deprecate loudly; audit for drift quarterly.

## Metric definitions

Each metric needs, in writing: name, formula, numerator/denominator, source table, filters,
granularity, owner, and known biases.

- One definition, one owner, one dashboard. Disagreement about a number is a governance failure.
- Distinguish **input metrics** (you control) from **outcome metrics** (you hope for).
- A north-star metric needs a tree: which two or three levers move it, and how.
- Guardrail metrics matter as much as target metrics: retention, refunds, support contacts, latency.

## KPI and dashboard design

- **One dashboard per audience**: executive, product, operations. Different questions, different
  views.
- Top row: 3–5 numbers with trend and target. Below: the drivers, then the detail.
- Every chart answers a question in its title ("Signups down 12% week over week", not "Signups").
- Show comparison (previous period, target, cohort) — a number alone is not information.
- Annotate releases and incidents on the time axis; without them, every chart lies about causality.
- Accessibility: colour-blind-safe palettes, direct labels, no colour-only encoding, data tables
  available, alt text for each chart.

## Product analytics

- Define **activation** as a behaviour, not a signup; name the event that proves first value.
- Cohorts by acquisition channel and by signup week; retention curves, not averages.
- Funnels with step-level drop-off; check for instrumentation gaps before believing a cliff.
- Session and journey analysis to generate hypotheses; experiments to test them.
- Churn reasons coded from interviews and cancellation surveys, not inferred from silence.

## Experiments

- Pre-register: hypothesis, primary metric, guardrails, sample size, duration.
- One primary metric; multiple comparisons invite false positives.
- Check for sample-ratio mismatch before reading results.
- Decide the action **before** the result arrives; otherwise you will rationalise.
- Record inconclusive results; they are the majority and they are informative.

## Attribution and consent

- Attribution is directional, not truth: last-click, first-touch and modelled attribution disagree
  by design.
- Under consent regimes, tracking requires a lawful basis; analytics without consent must be
  aggregate or absent.
- Document what is collected, where it goes and how long it is kept — this is the same inventory as
  privacy, not a parallel one.

## Observability data

- Logs, metrics, traces share a correlation id.
- Retain hot data briefly, warm data longer; cost grows with cardinality, not volume alone.
- Dashboards for reliability (SLOs, error budgets) are as important as business dashboards.

## Anti-patterns

- Vanity metrics: registered users, page views, impressions.
- Redefining a metric after a bad quarter.
- Dashboards with 40 charts and no decision.
- Experiments stopped when they look good.
- Tracking personal data because "it might be useful".
- Averages hiding a bimodal distribution.

## Verification

- [ ] Event taxonomy documented, versioned and enforced in code review
- [ ] Every KPI has a written definition, owner and source
- [ ] Core funnel instrumented and verified in staging
- [ ] Dashboards have targets, comparisons and annotations
- [ ] Charts accessible (palette, labels, table alternative)
- [ ] Experiment template requires pre-registration
- [ ] Consent respected in the collection layer
- [ ] Data quality checks run on the pipeline

## What the merge took from where

- **KPI and dashboard design** — wshobson/agents business analytics.
- **Product analytics practice** — Alireza Rezvani.
- **Analytics, event and attribution skills** — Corey Haines.
- **Data visualisation accessibility** — Community-Access.
- **Observability design** — Alireza Rezvani.
- **Added here** — the metric-definition contract, experiment pre-registration rules and the
  instrumentation audit.

## Sources

| Source repository | Original skill | Stars | Licence | Vendored copy |
| --- | --- | --- | --- | --- |
| [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) | `skills/analytics/SKILL.md` | 65473 | MIT | `sources/coreyhaines31--analytics.md` |
| [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) | `skills/events/SKILL.md` | 65473 | MIT | `sources/coreyhaines31--events.md` |
| [coreyhaines31/marketingskills](https://github.com/coreyhaines31/marketingskills) | `skills/attribution/SKILL.md` | 65473 | MIT | `sources/coreyhaines31--attribution.md` |
| [wshobson/agents](https://github.com/wshobson/agents) | `plugins/business-analytics/skills/kpi-dashboard-design/SKILL.md` | 43392 | MIT | `sources/wshobson--plugins-business-analytics-kpi-dashboard-design.md` |
| [alirezarezvani/claude-skills](https://github.com/alirezarezvani/claude-skills) | `product-team/skills/product-analytics/SKILL.md` | 31112 | MIT | `sources/alirezarezvani--product-team-product-analytics.md` |
| [alirezarezvani/claude-skills](https://github.com/alirezarezvani/claude-skills) | `engineering/skills/observability-designer/SKILL.md` | 31112 | MIT | `sources/alirezarezvani--engineering-observability-designer.md` |
| [plugin87/ux-ui-agent-skills](https://github.com/plugin87/ux-ui-agent-skills) | `.claude/skills/data-dashboard/SKILL.md` | 3301 | MIT | `sources/plugin87--claude-data-dashboard.md` |
| [Community-Access/accessibility-agents](https://github.com/Community-Access/accessibility-agents) | `skills/data-visualization-accessibility/SKILL.md` | 470 | MIT | `sources/community-access--data-visualization-accessibility.md` |

All sources are MIT licensed; full text and copyright notices in [`/THIRD-PARTY-NOTICES.md`](../../THIRD-PARTY-NOTICES.md).

---

## Repository pack (DATA-20) — verified 2026-12-10

Twenty links, chosen by hand and checked on the date above. They are pointers, not endorsements: nothing here was executed, and no licence assumption is safe until you read the repository's own file.

| # | Repository | What it is | Licence | State |
|---|---|---|---|---|
| 1 | [dbt-core](https://github.com/dbt-labs/dbt-core) | Professional playbook | Apache-2.0 | active |
| 2 | [airflow](https://github.com/apache/airflow) | Framework / library | Apache-2.0 | active |
| 3 | [duckdb](https://github.com/duckdb/duckdb) | Framework / library | MIT | active |
| 4 | [pandas](https://github.com/pandas-dev/pandas) | Framework / library | BSD-3-Clause | active |
| 5 | [great_expectations](https://github.com/great-expectations/great_expectations) | Testing / evaluation tool | Apache-2.0 | active |
| 6 | [superset](https://github.com/apache/superset) | Framework / library | Apache-2.0 | active |
| 7 | [metabase](https://github.com/metabase/metabase) | Framework / library | NOASSERTION | active |
| 8 | [streamlit](https://github.com/streamlit/streamlit) | Framework / library | Apache-2.0 | active |
| 9 | [spark](https://github.com/apache/spark) | Framework / library | Apache-2.0 | active |
| 10 | [polars](https://github.com/pola-rs/polars) | Framework / library | MIT | active |
| 11 | [kafka](https://github.com/apache/kafka) | Framework / library | Apache-2.0 | active |
| 12 | [prefect](https://github.com/PrefectHQ/prefect) | Framework / library | Apache-2.0 | active |
| 13 | [dagster](https://github.com/dagster-io/dagster) | Framework / library | Apache-2.0 | active |
| 14 | [jupyterlab](https://github.com/jupyterlab/jupyterlab) | Framework / library | BSD-3-Clause | active |
| 15 | [numpy](https://github.com/numpy/numpy) | Framework / library | NOASSERTION | active |
| 16 | [datafusion](https://github.com/apache/datafusion) | Framework / library | Apache-2.0 | active |
| 17 | [evidence](https://github.com/evidence-dev/evidence) | Framework / library | MIT | active |
| 18 | [pandera](https://github.com/unionai-oss/pandera) | Testing / evaluation tool | MIT | active |
| 19 | [redpanda](https://github.com/redpanda-data/redpanda) | Framework / library | NO LICENCE | archived |
| 20 | [lightdash](https://github.com/lightdash/lightdash) | Framework / library | NOASSERTION | active |

Roles that draw on this pack: `A2` `A4` `A6` `C6` `C7` `L5` `E3` `F1` `F2` `F5` `G1` `G2` `G3` `H1`.

Ask the whole directory with `skillrouter ask "…"`, or call the `search_repositories` MCP tool.
