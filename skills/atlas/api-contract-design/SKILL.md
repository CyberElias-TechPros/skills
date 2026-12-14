---
name: api-contract-design
description: Keep the planner's HTTP surface predictable: explicit methods, honest status codes, one error shape, and no endpoint without a caller. Use when working on BE-20 concerns in the Skills Directory repository; 12 verified sources, this app's gates and its anti-patterns.
license: CC-BY-4.0
version: "1.0.0"
metadata:
  pack: BE-20
  areas: T4, T5
  domain-master: skills/backend-and-apis/SKILL.md
---

# API contracts and error semantics

Keep the planner's HTTP surface predictable: explicit methods, honest status codes, one error shape, and no endpoint without a caller.

## When to use this

- Adding or changing a route in `planner/product/server.py`.
- A client needs a field that does not exist yet.
- An error is indistinguishable from an empty result.

## What this app already does

- Routing is hand-written regex dispatch in `planner/product/transport.py` and `planner/product/server.py`; there is no framework, so method and path checks are explicit and every route must reject the wrong method.
- Errors are `HttpError(status, message)` rendered as `{"error": ...}`; the SPA maps 401 to a sign-in redirect and shows the message otherwise.
- `HEAD` must answer with headers and no body on both servers; `test_recovery.py` asserts it.

## Procedure

1. Write the request and response shapes, including the failure codes, before the handler.
2. Validate types and lengths at the edge; never trust `body.get()` to be the right type.
3. Choose the status by the client's next action: 400 fix input, 401 sign in, 403 ask the owner, 404 not found, 409 conflict, 429 wait.
4. Keep responses additive; removing a field breaks a client you cannot see.
5. Rate-limit anything that sends mail, spends money or creates rows.
6. Add a test that calls the route as an anonymous user, a member and an owner.

## Gates — none of these may fail

```console
python3 -m unittest discover -s planner/tests -t .
python3 -c "import planner.product.server"
```

## Anti-patterns in this app

- Returning 200 with `{ok:false}` — monitoring sees success while the user sees failure.
- Leaking whether an account exists through a different status code.
- A route that accepts any method because the check was forgotten.

## Sources — 12 verified repositories

| Repository | Licence | State | Verified | What it is |
|---|---|---|---|---|
| [`apollographql/apollo-server`](https://github.com/apollographql/apollo-server) | MIT (permissive) | active | 2026-12-10 | 🌍 Spec-compliant and production ready JavaScript GraphQL server that lets you develop in a schema-first way.… |
| [`encode/django-rest-framework`](https://github.com/encode/django-rest-framework) | NOASSERTION (unclear) | active | 2026-12-10 | Web APIs for Django. 🎸 |
| [`appwrite/appwrite`](https://github.com/appwrite/appwrite) | BSD-3-Clause (permissive) | active | 2026-12-10 | The open-source cloud for agents & devs. Including Auth, Databases, Storage, Functions, Messaging, Hosting,… |
| [`django/django`](https://github.com/django/django) | BSD-3-Clause (permissive) | active | 2026-12-10 | The Web framework for perfectionists with deadlines. |
| [`expressjs/express`](https://github.com/expressjs/express) | MIT (permissive) | active | 2026-12-10 | Fast, unopinionated, minimalist web framework for node. |
| [`fastapi/fastapi`](https://github.com/fastapi/fastapi) | MIT (permissive) | active | 2026-12-10 | FastAPI framework, high performance, easy to learn, fast to code, ready for production |
| [`nestjs/nest`](https://github.com/nestjs/nest) | MIT (permissive) | active | 2026-12-10 | A progressive TypeScript framework for Node.js backends: from a small API in one file to efficient, scalable,… |
| [`spring-projects/spring-boot`](https://github.com/spring-projects/spring-boot) | Apache-2.0 (permissive) | active | 2026-12-10 | Spring Boot helps you to create Spring-powered, production-grade applications and services with absolute… |
| [`supabase/supabase`](https://github.com/supabase/supabase) | Apache-2.0 (permissive) | active | 2026-12-10 | The Postgres development platform. Supabase gives you a dedicated Postgres database to build your web,… |
| [`dotnet/aspnetcore`](https://github.com/dotnet/aspnetcore) | MIT (permissive) | active | 2026-12-10 | ASP.NET Core is a cross-platform .NET framework for building modern cloud-based web applications on Windows,… |
| [`drizzle-team/drizzle-orm`](https://github.com/drizzle-team/drizzle-orm) | Apache-2.0 (permissive) | active | 2026-12-10 | ORM |
| [`fastify/fastify`](https://github.com/fastify/fastify) | MIT (permissive) | active | 2026-12-10 | Fast and low overhead web framework, for Node.js |

These are catalogue rows verified on 2026-12-10; the licence shown is what GitHub reports. Read a licence before copying code, and prefer the repository's own documentation over any summary. The generic method for this discipline is [`skills/backend-and-apis/SKILL.md`](../../backend-and-apis/SKILL.md); this file is the app-specific procedure derived from it and from these sources.

---

Generated by `tools/build_atlas.py` from `tools/atlas_source.py` and `app/data/catalogue.json`. Do not edit by hand.
