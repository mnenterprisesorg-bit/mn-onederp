# ADR-002 — Database-per-Tenant Architecture

**Status:** Accepted (frozen at Phase 4, carried forward unchanged)

## Context

BRS (Phase 2, frozen) required both cloud-hosted SaaS and On-Premise
deployment of the same codebase, with strict tenant data isolation and no
architectural difference between deployment modes at the application-code
level. Phase 4 (Database Architecture) had to choose a multi-tenancy
model that satisfied both the isolation requirement and the dual-
deployment requirement simultaneously.

## Decision

**One PostgreSQL database per tenant**, plus a single shared platform
database for cross-tenant concerns (tenant registry, Super Admin
identity, platform billing). No `tenant_id` column appears anywhere in a
tenant-scoped table — isolation is at the database-instance level, not a
row-level filter (Phase 4 Section 1.1).

## Alternatives Considered

- **Shared database, `tenant_id` column on every table (row-level
  isolation)** — rejected: a single missed `WHERE tenant_id = ?` filter
  anywhere in the codebase becomes a cross-tenant data leak; this
  architecture makes that class of bug structurally impossible instead of
  relying on every query author remembering the filter.
- **Schema-per-tenant within one database** — rejected: On-Premise
  deployment (BRS Section 5.1) needs to run a *single* tenant with no
  dependency on a shared multi-tenant database server at all; schema-per-
  tenant still assumes one server hosting every tenant's schema, which
  doesn't cleanly decompose into "ship one tenant's database alone."
  Database-per-tenant does: an On-Premise install is just one tenant
  database, structurally identical to one SaaS tenant's database.
- **Separate application deployment per tenant** — rejected: defeats the
  "one codebase, no per-tenant code branching" requirement and multiplies
  operational burden at SaaS scale (Year-1 target: up to 20 companies).

## Consequences

- Tenant context resolution (ADR-003) becomes the single most
  security-critical piece of the backend — every request must resolve to
  exactly one tenant database before any query runs.
- Cross-tenant reporting or analytics (if ever needed) requires an
  explicit aggregation layer querying multiple tenant databases — there is
  no single table a cross-tenant query can `GROUP BY tenant_id` on. This
  is an accepted tradeoff, not an oversight: the frozen BRS never
  specified cross-tenant reporting as a requirement.
- Platform-authored, tenant-replicated reference data (roles, permissions,
  notification event types — Phase 4 Section 23) exists because of this
  choice: data that's logically "shared" still has to be physically copied
  into each tenant database, since no tenant database can hold a live FK
  into the platform database.
- Database migrations run once per tenant database, not once globally —
  Master Implementation Roadmap Section 4 and 8's Definition of Done both
  account for this explicitly.

## Future Review Criteria

This is treated as effectively permanent — it's load-bearing for the
dual-deployment requirement that's been fixed since Phase 1. Revisit only
if the dual-deployment (SaaS + On-Premise) requirement itself is ever
formally changed via a Change Request against BRS Section 5.1 — nothing
short of that should reopen this decision.
