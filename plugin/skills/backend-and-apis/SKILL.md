---
name: backend-and-apis
description: Use when designing or changing server-side systems — API contracts, schema and migrations, data access, service boundaries, Node/FastAPI patterns and SQL performance. Synthesised from eight agent skills on backend, database and interface design.
license: CC-BY-4.0
version: "1.0.0"
---

# Backend and APIs — master skill

Backend work is judged by three things: **correctness under concurrency, clarity of contract, and the
ability to change the schema without an outage.**

## When to use this

- Designing an endpoint, a schema, a migration or a service boundary.
- Reviewing an API before external consumers depend on it.
- Diagnosing a slow query, a duplicate write, or a state that "shouldn't be possible".

## API design

- **Model the domain, not the database.** Resources are nouns; actions are verbs only when an
  operation genuinely is not CRUD.
- **Contract first**: write the OpenAPI/AsyncAPI document, review it, then implement. Consumers
  should never discover semantics from behaviour.
- **Every mutating endpoint is idempotent** via a client-supplied key, or explicitly documented as
  not safe to retry.
- **Errors are data**: stable machine code, human message, field-level detail, request id. Use
  RFC 9457 `problem+json` rather than a bespoke envelope.
- **Pagination is cursor-based** for anything that grows; offset pagination breaks under writes.
- **Versioning**: additive changes ship freely; breaking changes need a version, a deprecation
  window measured in months, and a migration guide.
- **Rate limits and quotas** are part of the contract, with `Retry-After` and documented headers.
- **Timeouts on everything**, including your own database calls.

## Schema design

- Name tables and columns for the domain, in the singular or plural — but consistently.
- **Every table has a primary key**; every foreign key has an index.
- Use `NOT NULL` by default and default values deliberately; nullable columns accumulate meaning.
- Store money as integer minor units plus currency; never float.
- Store timestamps in UTC, with time zone only where the domain requires it.
- Soft deletes need a reason, an index and a purge job; otherwise they are data debt.
- Constrain in the database (unique, check, foreign key) — application logic drifts, constraints do
  not.

## Migrations

1. **Backwards-compatible first**: add nullable → backfill → switch reads → enforce constraint →
   remove old path. Never destructive in one step.
2. **Rehearse on a production-shaped copy**, and record row counts and checksums before and after.
3. **Migrations run in the pipeline**, are idempotent, and have a tested rollback or a documented
   forward-fix.
4. **Long migrations block writes**: batch, throttle, and monitor lock contention.
5. **Never edit an applied migration.** Add a new one.

## Transactions and concurrency

- Know your isolation level and what it does not protect you from.
- Use `SELECT … FOR UPDATE` (or equivalent) where read-then-write races matter.
- Assume at-least-once delivery for queues; make consumers idempotent.
- Handle the duplicate: unique constraint plus upsert beats check-then-insert.
- Background jobs need visibility, retry with backoff and jitter, and a dead-letter path.

## SQL performance

- Read the query plan before adding an index. An index that does not match the predicate is a cost.
- Composite index order follows equality → range → sort.
- Avoid `SELECT *` on wide tables in hot paths; avoid N+1 by batching or joins.
- Paginate in the database, not in memory.
- Watch for functions on indexed columns in `WHERE`; they disable the index.
- Measure with realistic data volume; test data of 100 rows hides everything.

## Service boundaries

- Split a service when a **change** or **failure** boundary justifies it, not for symmetry.
- One owner per table. Shared database across services is a distributed monolith.
- Synchronous calls for user-facing reads; asynchronous for side effects.
- Every external call: timeout, retry with jitter, circuit breaker, and a degraded response.

## Review checklist

- [ ] Contract documented and reviewed before implementation
- [ ] Authorisation checked per object, not just per route
- [ ] Idempotency on all writes that can be retried
- [ ] Errors machine-readable with request ids
- [ ] Indexes justified by query plans
- [ ] Migration backwards-compatible, rehearsed, with rollback
- [ ] Rate limits on expensive and public endpoints
- [ ] Logs and traces carry correlation ids, no personal data
- [ ] Timeouts and retries configured on every dependency

## Anti-patterns

- Returning 200 with `{success:false}`.
- Timestamps as strings in local time.
- Business logic in the database and in three services simultaneously.
- Unbounded queries behind a public endpoint.
- Breaking change shipped as a "minor".
- Storing money as float, and finding out at reconciliation.

## What the merge took from where

- **API design and interface contracts** — Jeffallan and Addy Osmani.
- **PostgreSQL table design and database migration practice** — wshobson/agents.
- **Node backend patterns** — wshobson/agents.
- **SQL performance** — Jeffallan's SQL skill.
- **Senior backend engineering** — Alireza Rezvani.
- **Added here** — the expand/contract migration sequence, concurrency rules, and the review
  checklist.

## Sources

| Source repository | Original skill | Stars | Licence | Vendored copy |
| --- | --- | --- | --- | --- |
| [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) | `skills/api-and-interface-design/SKILL.md` | 123827 | MIT | `sources/addyosmani--api-and-interface-design.md` |
| [wshobson/agents](https://github.com/wshobson/agents) | `plugins/database-design/skills/postgresql-table-design/SKILL.md` | 43392 | MIT | `sources/wshobson--plugins-database-design-postgresql-table-design.md` |
| [wshobson/agents](https://github.com/wshobson/agents) | `plugins/javascript-typescript/skills/nodejs-backend-patterns/SKILL.md` | 43392 | MIT | `sources/wshobson--plugins-javascript-typescript-nodejs-backend-patterns.md` |
| [wshobson/agents](https://github.com/wshobson/agents) | `plugins/framework-migration/skills/database-migration/SKILL.md` | 43392 | MIT | `sources/wshobson--plugins-framework-migration-database-migration.md` |
| [alirezarezvani/claude-skills](https://github.com/alirezarezvani/claude-skills) | `engineering-team/skills/senior-backend/SKILL.md` | 31112 | MIT | `sources/alirezarezvani--engineering-team-senior-backend.md` |
| [Jeffallan/claude-skills](https://github.com/Jeffallan/claude-skills) | `plugin/skills/api-designer/SKILL.md` | 12643 | MIT | `sources/jeffallan--plugin-api-designer.md` |
| [Jeffallan/claude-skills](https://github.com/Jeffallan/claude-skills) | `plugin/skills/fastapi-expert/SKILL.md` | 12643 | MIT | `sources/jeffallan--plugin-fastapi-expert.md` |
| [Jeffallan/claude-skills](https://github.com/Jeffallan/claude-skills) | `plugin/skills/sql-pro/SKILL.md` | 12643 | MIT | `sources/jeffallan--plugin-sql-pro.md` |

All sources are MIT licensed; full text and copyright notices in [`/THIRD-PARTY-NOTICES.md`](../../THIRD-PARTY-NOTICES.md).

---

## Repository pack (BE-20) — verified 2026-12-10

Twenty links, chosen by hand and checked on the date above. They are pointers, not endorsements: nothing here was executed, and no licence assumption is safe until you read the repository's own file.

| # | Repository | What it is | Licence | State |
|---|---|---|---|---|
| 1 | [fastapi](https://github.com/fastapi/fastapi) | Framework / library | MIT | active |
| 2 | [prisma](https://github.com/prisma/prisma) | Framework / library | Apache-2.0 | active |
| 3 | [supabase](https://github.com/supabase/supabase) | Framework / library | Apache-2.0 | active |
| 4 | [nest](https://github.com/nestjs/nest) | Framework / library | MIT | active |
| 5 | [temporal](https://github.com/temporalio/temporal) | Framework / library | MIT | active |
| 6 | [django](https://github.com/django/django) | Framework / library | BSD-3-Clause | active |
| 7 | [spring-boot](https://github.com/spring-projects/spring-boot) | Framework / library | Apache-2.0 | active |
| 8 | [express](https://github.com/expressjs/express) | Framework / library | MIT | active |
| 9 | [appwrite](https://github.com/appwrite/appwrite) | Framework / library | BSD-3-Clause | active |
| 10 | [laravel](https://github.com/laravel/laravel) | Framework / library | NO LICENCE | active |
| 11 | [pocketbase](https://github.com/pocketbase/pocketbase) | Framework / library | MIT | archived |
| 12 | [trpc](https://github.com/trpc/trpc) | Testing / evaluation tool | MIT | active |
| 13 | [aspnetcore](https://github.com/dotnet/aspnetcore) | Framework / library | MIT | active |
| 14 | [fastify](https://github.com/fastify/fastify) | Framework / library | MIT | active |
| 15 | [drizzle-orm](https://github.com/drizzle-team/drizzle-orm) | Framework / library | Apache-2.0 | active |
| 16 | [hono](https://github.com/honojs/hono) | Framework / library | MIT | active |
| 17 | [graphql-engine](https://github.com/hasura/graphql-engine) | Framework / library | Apache-2.0 | active |
| 18 | [graphql-js](https://github.com/graphql/graphql-js) | Framework / library | MIT | active |
| 19 | [apollo-server](https://github.com/apollographql/apollo-server) | Framework / library | MIT | active |
| 20 | [django-rest-framework](https://github.com/encode/django-rest-framework) | Framework / library | NOASSERTION | active |

Roles that draw on this pack: `A7` `C2` `C4` `C5` `C6` `C12`.

Ask the whole directory with `skillrouter ask "…"`, or call the `search_repositories` MCP tool.
