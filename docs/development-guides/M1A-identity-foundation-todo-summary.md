# Milestone M1A — TODO Summary with Justification

Every TODO/DECISION introduced or updated in this milestone, in one
place, per the milestone's own requirement ("If any future dependency is
required but cannot yet be implemented, mark it with a clear TODO
explaining why").

## New TODOs (introduced in this milestone)

### 1. `app/models/user_role.py` — `branch_id` has no enforced foreign key
**Why:** Phase 4 Section 23.5 specifies `branch_id UUID → branch(id)`, but
`branch` (Module 1, Organization Management) is explicitly out of scope
for this milestone. Implemented as a plain nullable UUID column.
**Resolves when:** Module 1's `branch` model is built — add the FK
constraint via a new migration at that point, per Phase 4's own
Database Dependency Register pattern (a forward reference, not a bug).

### 2. `app/models/role.py` / `app/models/permission.py` — platform-authored master copy not built
**Why:** Phase 4 Section 23.3 describes `role`/`permission` as
platform-authored, tenant-replicated — two physical copies. This
milestone builds only the tenant-side replicated copy (what RBAC checks
actually query). The platform-scope authoring table and the replication
mechanism itself are a distinct concern.
**Resolves when:** A dedicated pass builds `app/platform/models/role.py`
(and `permission.py`) plus the replication job — not yet scheduled as a
named milestone.

## Pre-existing TODOs, updated to reflect current reality (not resolved)

### 3. `app/core/security.py` — current-user lookup still stubbed
**Why now different from M0:** at Milestone M0, this was blocked because
`app_user` didn't exist. It now exists (this milestone). The TODO is
updated to say so — but wiring authentication logic to actually query it
remains explicitly out of scope for THIS milestone too ("DO NOT
implement: Login API, JWT Authentication, Current User Endpoint,
Authentication Middleware"). The blocker changed from "model missing" to
"deliberately out of scope"; the TODO's wording now says which.
**Resolves when:** A dedicated Authentication milestone (not yet begun,
per this milestone's explicit STOP instruction).

### 4. `app/db/tenant_context.py` — tenant identifier extraction still a placeholder header read
**Why still open:** unchanged from M0 — this depends on `tenant_company`
(a platform-scope model), which remains unbuilt; this milestone only
built tenant-scope entities. Also explicitly out of scope this milestone
("Tenant Resolution Logic").
**Resolves when:** `tenant_company` is built (a platform-scope pass, not
yet scheduled) AND a dedicated Authentication/Tenant-Resolution milestone
wires the real lookup.

## Specification gaps found during implementation (flagged, not resolved — no documentation was changed)

Per this milestone's explicit instruction ("No documentation changes are
permitted unless approved through a formal Change Request"), none of the
three gaps below were fixed by editing Phase 4. Each is implemented via
the most defensible inference from Phase 4's own established patterns
elsewhere, with the inference itself flagged in code and here.

### 5. `role.name` — no explicit UNIQUE constraint stated in Phase 4 Section 23.3
Every comparable "definition" table in Phase 4 (`site_type_definition`,
`asset_domain_definition`, `relationship_type_definition`) explicitly
states `Unique: lower(name) where is_deleted=false`; `role` does not.
This is the same category of gap CR-004 already found and fixed for
`tenant_channel_config` — but is a *new* instance, on a different table,
not covered by that already-approved CR. Implemented without the
constraint, exactly as frozen; `RoleService` enforces uniqueness at the
application level as a best-effort substitute, explicitly noted as not a
guarantee in `services/role.py`'s own docstring.
**Candidate for:** a future Change Request against Phase 4 Section 23.3,
parallel in shape to CR-004.

### 6. `permission`'s column list — never explicitly stated in Phase 4 Section 23.4
Section 23.4 describes `permission`'s purpose precisely but never gives
an explicit column list (unlike every other Section 23 entity). Inferred
the same `id` + `name` + Tier 1 shape as `role`, with `name` sized to 100
characters rather than `role`'s 50 (matching Section 23.4's own longer
example permission names).
**Candidate for:** a future Change Request against Phase 4 Section 23.4
to state this explicitly.

### 7. `role_permission`'s column list beyond the two FKs — never explicitly stated
Section 23.4 names only `role_id`/`permission_id`. Inferred a UUID
surrogate `id` primary key plus a `UNIQUE(role_id, permission_id)`
constraint, matching the consistent pattern used by every other join/link
table across all of Phase 4 (never a composite primary key).
**Candidate for:** the same future Change Request as item 6, or a
separate one — your call.

## Testing gaps (explicitly marked, not hidden)

### 8. Model/repository integration tests are `skip`-marked
`tests/identity/test_models_and_repositories_integration.py` contains
real test bodies (not placeholders) but is marked `pytest.mark.skip`
because no live PostgreSQL database is reachable in this environment.
**Resolves when:** run against `infra/docker-compose.yml`'s `platform-db`
service (pointed at a tenant-scoped test database) in an environment with
network/Docker access.

## Summary Table

| # | Item | Type | Blocking scope |
|---|---|---|---|
| 1 | `user_role.branch_id` FK | Forward reference | Module 1 (`branch`) |
| 2 | `role`/`permission` platform-side copy | Deferred build | Not yet scheduled |
| 3 | Current-user lookup | Deferred, scope | Authentication milestone |
| 4 | Tenant identifier resolution | Deferred, scope + missing model | `tenant_company` + Authentication milestone |
| 5 | `role.name` uniqueness | Spec gap | Change Request candidate |
| 6 | `permission` column shape | Spec gap | Change Request candidate |
| 7 | `role_permission` column shape | Spec gap | Change Request candidate |
| 8 | Integration test execution | Environment gap | Live database access |
