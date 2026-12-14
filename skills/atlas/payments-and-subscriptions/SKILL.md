---
name: payments-and-subscriptions
description: Take money correctly: web-only checkout, idempotent webhooks, entitlements that follow the truth, and refunds that take access back. Use when working on BE-20 concerns in the Skills Directory repository; 12 verified sources, this app's gates and its anti-patterns.
license: CC-BY-4.0
version: "1.0.0"
metadata:
  pack: BE-20
  areas: S5, O5
  domain-master: skills/backend-and-apis/SKILL.md
---

# Payments, subscriptions and entitlements

Take money correctly: web-only checkout, idempotent webhooks, entitlements that follow the truth, and refunds that take access back.

## When to use this

- Changing plans, prices, entitlements or the checkout flow.
- Adding a webhook event or a customer-portal action.
- A payment succeeds but the account does not change — or the reverse.

## What this app already does

- `planner/product/billing.py` talks to Stripe over HTTP with no SDK; the webhook verifies the signature and `apply_event` is idempotent via a seen-events table.
- Entitlements live on the user row (`tier`, `subscription_status`), and the API returns credits and limits from `App.config()`.
- Payments are refused from the Android client (`X-Client`) by design: store policy and the product's own rule.

## Procedure

1. Model the states first: free, active, past_due, canceled, refunded, disputed.
2. Make every webhook handler idempotent and tolerant of out-of-order delivery.
3. Drive entitlements from the stored subscription state, never from the client.
4. Handle the unhappy paths: failed payment, retried payment, refund, chargeback, cancellation at period end.
5. Keep the customer id and subscription id, nothing else; card data never touches the server.
6. Test with signed payloads and a fake clock, not only with the Stripe dashboard.

## Gates — none of these may fail

```console
python3 -m unittest discover -s planner/tests -t .
python3 -m unittest planner.tests.test_product.Billing
```

## Anti-patterns in this app

- Granting access from `checkout.session.completed` alone and never revoking it.
- Verifying the webhook signature after parsing the body.
- A test-mode upgrade path reachable in production.

## Sources — 12 verified repositories

| Repository | Licence | State | Verified | What it is |
|---|---|---|---|---|
| [`appwrite/appwrite`](https://github.com/appwrite/appwrite) | BSD-3-Clause (permissive) | active | 2026-12-10 | The open-source cloud for agents & devs. Including Auth, Databases, Storage, Functions, Messaging, Hosting,… |
| [`django/django`](https://github.com/django/django) | BSD-3-Clause (permissive) | active | 2026-12-10 | The Web framework for perfectionists with deadlines. |
| [`expressjs/express`](https://github.com/expressjs/express) | MIT (permissive) | active | 2026-12-10 | Fast, unopinionated, minimalist web framework for node. |
| [`fastapi/fastapi`](https://github.com/fastapi/fastapi) | MIT (permissive) | active | 2026-12-10 | FastAPI framework, high performance, easy to learn, fast to code, ready for production |
| [`nestjs/nest`](https://github.com/nestjs/nest) | MIT (permissive) | active | 2026-12-10 | A progressive TypeScript framework for Node.js backends: from a small API in one file to efficient, scalable,… |
| [`spring-projects/spring-boot`](https://github.com/spring-projects/spring-boot) | Apache-2.0 (permissive) | active | 2026-12-10 | Spring Boot helps you to create Spring-powered, production-grade applications and services with absolute… |
| [`supabase/supabase`](https://github.com/supabase/supabase) | Apache-2.0 (permissive) | active | 2026-12-10 | The Postgres development platform. Supabase gives you a dedicated Postgres database to build your web,… |
| [`apollographql/apollo-server`](https://github.com/apollographql/apollo-server) | MIT (permissive) | active | 2026-12-10 | 🌍 Spec-compliant and production ready JavaScript GraphQL server that lets you develop in a schema-first way.… |
| [`dotnet/aspnetcore`](https://github.com/dotnet/aspnetcore) | MIT (permissive) | active | 2026-12-10 | ASP.NET Core is a cross-platform .NET framework for building modern cloud-based web applications on Windows,… |
| [`drizzle-team/drizzle-orm`](https://github.com/drizzle-team/drizzle-orm) | Apache-2.0 (permissive) | active | 2026-12-10 | ORM |
| [`fastify/fastify`](https://github.com/fastify/fastify) | MIT (permissive) | active | 2026-12-10 | Fast and low overhead web framework, for Node.js |
| [`hasura/graphql-engine`](https://github.com/hasura/graphql-engine) | Apache-2.0 (permissive) | active | 2026-12-10 | Blazing fast, instant realtime GraphQL APIs on all your data with fine grained access control, also trigger… |

These are catalogue rows verified on 2026-12-10; the licence shown is what GitHub reports. Read a licence before copying code, and prefer the repository's own documentation over any summary. The generic method for this discipline is [`skills/backend-and-apis/SKILL.md`](../../backend-and-apis/SKILL.md); this file is the app-specific procedure derived from it and from these sources.

---

Generated by `tools/build_atlas.py` from `tools/atlas_source.py` and `app/data/catalogue.json`. Do not edit by hand.
