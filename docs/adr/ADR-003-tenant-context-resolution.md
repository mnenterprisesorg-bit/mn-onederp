# ADR-003 — Tenant Context Resolution

**Status:** Accepted (mechanism skeleton implemented at Milestone M0; full
resolution deferred, see Consequences)

## Context

Given ADR-002's database-per-tenant model, every incoming request must be
resolved to exactly one tenant database before any business logic runs.
Coding Standards Section 9 names this "the single most important rule in
this document": no code path may construct a database query without an
established tenant scope. This needed a concrete mechanism, not just a
principle, once M0 moved to actual code.

## Decision

A **FastAPI dependency chain** (`app/db/tenant_context.py`) that every
tenant-scoped router depends on, structured as: extract a tenant
identifier from the request → resolve it to a database connection string
→ yield a request-scoped SQLAlchemy session bound to that tenant's
database. No router or service constructs a session any other way — the
dependency is the *only* sanctioned path.

## Alternatives Considered

- **Middleware-based tenant resolution (set on `request.state`, read
  ad hoc)** — rejected: a service could still access `request.state`
  directly and bypass the dependency chain; a FastAPI dependency that
  routers must explicitly declare makes the tenant-session requirement
  visible in every route signature, not just conventionally followed.
- **Thread-local / context-var global tenant state** — rejected: harder
  to unit-test (a test has to manipulate global state to simulate a
  tenant, rather than simply injecting a `TenantContext` value), and
  Coding Standards Section 13 explicitly prohibits dependencies "reached
  from global/module-level mutable state."
- **Resolve tenant from subdomain (e.g., `acme.mnonederp.com`)** —
  considered as the eventual production mechanism, not rejected outright,
  but not implemented in the M0 skeleton: it requires DNS/routing
  infrastructure decisions out of scope for a code skeleton. The current
  skeleton resolves from a request header as an explicitly-marked
  placeholder (see the TODO in `tenant_context.py`) specifically because a
  header is trivially spoofable and must not be trusted in a non-skeleton
  build — subdomain-based (or verified-JWT-claim-based) resolution is the
  intended real mechanism.

## Consequences

- Every future module's routers depend on `get_tenant_session` (or a
  narrower dependency built on top of it) — this is now the established
  pattern, not a per-module choice.
- The current skeleton's tenant→DSN resolution is a placeholder (string
  templating), explicitly TODO'd to become a real query against the
  platform database's `tenant_company` table once that model exists
  (Cross-Cutting Platform Foundation entity-model milestone). Building
  against a model that didn't exist yet at M0 would have meant guessing at
  a shape not yet authorized.
- The identifier-extraction step (currently a spoofable header) MUST be
  replaced with a verified-JWT-claim read before any real tenant data is
  ever at risk — this is not optional hardening, it's the difference
  between a working skeleton and a security hole, and is called out
  explicitly in code, not left implicit.

## Future Review Criteria

Mandatory review at the Cross-Cutting Platform Foundation entity-model
milestone (the next scoped pass after this repository-hardening one): the
two TODOs above (`tenant_context.py`, `security.py`) must both be resolved
together, since they're the same underlying gap — real user identity
resolution and real tenant identity resolution both depend on the same
Foundation models existing. Neither ships to any real tenant's data
without both being closed.
