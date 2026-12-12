---
name: devops-sre
description: Use when building delivery and reliability — CI/CD pipelines, containers and Kubernetes, Helm, deployment strategy, observability, chaos testing and incident readiness. Synthesised from eight agent skills on DevOps, Kubernetes and SRE practice.
license: CC-BY-4.0
version: "1.0.0"
---

# DevOps and SRE — master skill

Delivery and reliability are one discipline: if you cannot deploy safely and often, you cannot be
reliable, and if you cannot observe it, you cannot deploy it.

## When to use this

- Setting up or repairing a pipeline.
- Choosing a deployment strategy or a Kubernetes layout.
- Defining SLOs, alerts, on-call or incident process.
- Before a launch that expects a traffic spike.

## Pipeline

Every commit should be able to reach production without a human doing anything unusual.

1. **Fast feedback first**: lint, type-check, unit tests in under five minutes.
2. **Build once, promote the artefact** through environments; never rebuild per environment.
3. **Preview environment per pull request**, destroyed on merge.
4. **Migrations run in the pipeline**, are idempotent, and are separate from application startup.
5. **Secrets** come from a manager at runtime; never in the image, the repo or the pipeline logs.
6. **Rollback is a command**, rehearsed, including data considerations.
7. **Feature flags** decouple deploy from release; every flag has an owner and an expiry.

## Containers and Kubernetes

- Pin base images by digest; rebuild regularly for patches.
- Run as non-root, read-only filesystem where possible, no shell in production images.
- **Requests and limits set** on every container; unbounded pods take the node down with them.
- **Readiness and liveness probes** distinct: readiness for traffic, liveness for restart — never
  point liveness at a dependency.
- PodDisruptionBudgets for anything that must survive node draining.
- Namespaces per environment; NetworkPolicies for anything multi-tenant.
- Horizontal scaling on a signal that leads load (queue depth, concurrency), not CPU alone.
- Resource quotas per namespace to stop one team starving another.
- Helm or Kustomize for templating; values per environment; no manual `kubectl edit` in production.

## Deployment strategy

| Strategy | Use when |
| --- | --- |
| Rolling | Default for stateless services |
| Blue/green | Instant rollback matters more than cost |
| Canary (5% → 50% → 100%) | Risk is behavioural, not infrastructural |
| Feature flag / dark launch | Code must ship before behaviour is enabled |

Always know: how to roll back, how long it takes, and what happens to in-flight work.

## Observability

- **Three signals, one correlation id**: logs (events), metrics (rates and distributions), traces
  (causality).
- **SLOs** per user-facing capability: availability and latency, measured at the edge.
- **Error budget** drives the conversation: when it is exhausted, reliability work outranks features.
- **Alert on symptoms users feel**, not on CPU. Every alert has a runbook and a person.
- Dashboards answer "is it healthy?" in one screen; drill-downs are separate.
- Cost is a signal too: unit cost per request, per tenant, per active user.

## Chaos and drills

- Start with the cheapest failure: kill a pod, expire a token, block an egress route.
- Test **restore**, not backup: restore into a clean environment and time it against RTO/RPO.
- Inject latency and packet loss, not just hard failures.
- Run game days quarterly; record what surprised you; fix the runbook, not just the system.

## Incident readiness

- Severity definitions with examples; a named incident commander; a comms channel.
- Templates for: internal update, customer status, regulator notification (where duties apply).
- Timeline captured live; postmortem within 48 hours; one dated owned action.
- Follow-through tracked; repeat incidents are a process failure, not bad luck.

## Cost and capacity

- Load test at 3–5× expected peak, with the failure point identified.
- Know the first three bottlenecks and the cost of the next order of magnitude.
- Autoscale with a ceiling; a runaway autoscaler is a billing incident.
- Alert at 50/80/100% of budget on every variable-cost service.

## Anti-patterns

- Manual production changes with no record.
- Alerts nobody acts on.
- SLOs with no error budget.
- Backups never restored.
- A pipeline that takes 45 minutes, so people batch changes.
- Kubernetes for a product that needs three containers.

## Verification

- [ ] Deploy and rollback both one command, both rehearsed
- [ ] Preview environment per PR
- [ ] Every service has probes, limits and an SLO
- [ ] Alerts routed to a person with a runbook link
- [ ] Restore drill completed and timed within the last six months
- [ ] Load test at target multiple with bottleneck ranking
- [ ] Budget alerts on infrastructure and third parties
- [ ] Incident plan, rota and templates current

## What the merge took from where

- **DevOps, Kubernetes and chaos engineering** — Jeffallan.
- **Kubernetes depth** — Lukas Niessen's dedicated skill.
- **CI/CD pipeline construction** — Alireza Rezvani and Addy Osmani.
- **Helm scaffolding and service-mesh observability** — wshobson/agents.
- **Added here** — the deployment-strategy table, the cost-as-signal rule, and the drill cadence.

## Sources

| Source repository | Original skill | Stars | Licence | Vendored copy |
| --- | --- | --- | --- | --- |
| [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) | `skills/ci-cd-and-automation/SKILL.md` | 123827 | MIT | `sources/addyosmani--ci-cd-and-automation.md` |
| [wshobson/agents](https://github.com/wshobson/agents) | `plugins/kubernetes-operations/skills/helm-chart-scaffolding/SKILL.md` | 43392 | MIT | `sources/wshobson--plugins-kubernetes-operations-helm-chart-scaffolding.md` |
| [wshobson/agents](https://github.com/wshobson/agents) | `plugins/cloud-infrastructure/skills/service-mesh-observability/SKILL.md` | 43392 | MIT | `sources/wshobson--plugins-cloud-infrastructure-service-mesh-observability.md` |
| [alirezarezvani/claude-skills](https://github.com/alirezarezvani/claude-skills) | `engineering/skills/ci-cd-pipeline-builder/SKILL.md` | 31112 | MIT | `sources/alirezarezvani--engineering-ci-cd-pipeline-builder.md` |
| [Jeffallan/claude-skills](https://github.com/Jeffallan/claude-skills) | `plugin/skills/devops-engineer/SKILL.md` | 12643 | MIT | `sources/jeffallan--plugin-devops-engineer.md` |
| [Jeffallan/claude-skills](https://github.com/Jeffallan/claude-skills) | `plugin/skills/kubernetes-specialist/SKILL.md` | 12643 | MIT | `sources/jeffallan--plugin-kubernetes-specialist.md` |
| [Jeffallan/claude-skills](https://github.com/Jeffallan/claude-skills) | `plugin/skills/chaos-engineer/SKILL.md` | 12643 | MIT | `sources/jeffallan--plugin-chaos-engineer.md` |
| [LukasNiessen/kubernetes-skill](https://github.com/LukasNiessen/kubernetes-skill) | `SKILL.md` | 513 | MIT | `sources/lukasniessen--skill-md.md` |

All sources are MIT licensed; full text and copyright notices in [`/THIRD-PARTY-NOTICES.md`](../../THIRD-PARTY-NOTICES.md).

---

## Repository pack (SRE-20) — verified 2026-12-10

Twenty links, chosen by hand and checked on the date above. They are pointers, not endorsements: nothing here was executed, and no licence assumption is safe until you read the repository's own file.

| # | Repository | What it is | Licence | State |
|---|---|---|---|---|
| 1 | [kubernetes](https://github.com/kubernetes/kubernetes) | Framework / library | Apache-2.0 | active |
| 2 | [terraform](https://github.com/hashicorp/terraform) | Framework / library | NOASSERTION | active |
| 3 | [argo-cd](https://github.com/argoproj/argo-cd) | Framework / library | Apache-2.0 | active |
| 4 | [prometheus](https://github.com/prometheus/prometheus) | Framework / library | Apache-2.0 | active |
| 5 | [opentelemetry-collector](https://github.com/open-telemetry/opentelemetry-collector) | Framework / library | Apache-2.0 | active |
| 6 | [netdata](https://github.com/netdata/netdata) | Framework / library | GPL-3.0 | active |
| 7 | [grafana](https://github.com/grafana/grafana) | Framework / library | AGPL-3.0 | active |
| 8 | [moby](https://github.com/moby/moby) | Framework / library | Apache-2.0 | active |
| 9 | [ansible](https://github.com/ansible/ansible) | Framework / library | GPL-3.0 | active |
| 10 | [opentofu](https://github.com/opentofu/opentofu) | Framework / library | MPL-2.0 | active |
| 11 | [loki](https://github.com/grafana/loki) | Framework / library | AGPL-3.0 | active |
| 12 | [jenkins](https://github.com/jenkinsci/jenkins) | Framework / library | MIT | active |
| 13 | [pulumi](https://github.com/pulumi/pulumi) | Framework / library | Apache-2.0 | active |
| 14 | [cilium](https://github.com/cilium/cilium) | Framework / library | Apache-2.0 | active |
| 15 | [jaeger](https://github.com/jaegertracing/jaeger) | Framework / library | Apache-2.0 | active |
| 16 | [sentry](https://github.com/getsentry/sentry) | Framework / library | NOASSERTION | active |
| 17 | [flux2](https://github.com/fluxcd/flux2) | Framework / library | Apache-2.0 | active |
| 18 | [chaos-mesh](https://github.com/chaos-mesh/chaos-mesh) | Framework / library | Apache-2.0 | active |
| 19 | [runner](https://github.com/actions/runner) | Framework / library | MIT | active |
| 20 | [tempo](https://github.com/grafana/tempo) | Framework / library | AGPL-3.0 | active |

Roles that draw on this pack: `C5` `C8` `C11` `E1` `E4` `E5`.

Ask the whole directory with `skillrouter ask "…"`, or call the `search_repositories` MCP tool.
