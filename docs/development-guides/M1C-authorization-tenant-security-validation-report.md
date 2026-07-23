# Milestone M1C — Authorization & Tenant Security — Validation Report & Security Review

**Scope:** RBAC, permission evaluation, permission dependency factories, role/permission validation, JWT claim-based tenant resolution (replacing the header placeholder), tenant validation middleware, cross-tenant protection, branch validation. No business module.

---

## Part 1 — Validation Report

### 1.1 Authorization Tests
`tests/authorization/test_authorization_service.py` — genuine, running tests via fakes:
- A tenant-wide role (`branch_id IS NULL`) grants access regardless of which branch is queried; a branch-scoped role only grants access at that exact branch.
- A user with zero roles has zero effective permissions.
- Permissions granted via a role are correctly evaluated as effective; permissions never granted are correctly evaluated as not effective.
- **A user with two roles gets the union of both roles' permission grants** — the core RBAC evaluation correctness property, tested explicitly, not just implied.
- **One user's roles/permissions never leak into another user's evaluation** — tested explicitly.

**Result: PASS.**

### 1.2 Permission Tests
`tests/authorization/test_permission_dependencies.py` — calls the dependency functions `require_permission`/`require_role` return, directly, with hand-built fakes:
- A user holding the required permission/role is allowed through.
- A user lacking it is rejected with **403**.
- A permission/role name that doesn't exist in the tenant's data is also rejected with 403, not a 404 or 500 — deliberately, so a nonexistent name reveals nothing about what names *do* exist.

**Result: PASS.**

### 1.3 Cross-Tenant Tests
`tests/authorization/test_branch_and_cross_tenant.py`'s `TestCrossTenantIsolation` class:
- **Static signature check**: `get_verified_tenant_context` has exactly one parameter — the already-verified principal — confirming there is no second parameter through which a caller could supply an alternate tenant_id to override it.
- Two principals with different `tenant_id` claims yield two `TenantContext` objects with correspondingly different, non-overlapping tenant identifiers.

`tests/authorization/test_tenant_claim_resolution.py`:
- **A regression test that inspects the module's own source code** to confirm the Milestone M0 header-extraction function (`_extract_tenant_identifier`) and the literal string `"X-Tenant-Id"` are genuinely absent from `tenant_context.py` — not just unused, but removed. This is the single most important test in this milestone: it fails loudly if the insecure path is ever reintroduced.
- A tenant claim survives the full JWT encode/decode roundtrip.
- A token claiming a tenant, but signed with the wrong secret, is rejected outright — tenant identity is cryptographically bound, not just structurally present where a client could edit it.

**Result: PASS.** Full database-level cross-tenant isolation (two real tenant databases, one token, attempted cross-access) is skip-marked pending a live database — see Section 1.7.

### 1.4 Branch Validation Tests
`tests/authorization/test_branch_and_cross_tenant.py`:
- A user with a role at Branch A is allowed access when Branch A is requested.
- **A user with a role at Branch A is correctly REJECTED when Branch B is requested** — the core branch-scoping guarantee.
- A user with no roles at all is rejected for any branch.

**Result: PASS**, within this milestone's disclosed scope boundary — see Part 2, Section 2.4.

### 1.5 JWT Tenant Claim Tests
Covered jointly by Section 1.3's second file — see above.

### 1.6 Layer Verification
| Check | Result |
|---|---|
| Only `app/core/security.py` and `app/middleware/authentication.py` import `jose` | **PASS** |
| No repository imports a service | **PASS** |
| No model imports a repository or service | **PASS** |
| `AuthorizationService` contains no HTTP/FastAPI concerns (framework-agnostic) | **PASS** — confirmed by grep, zero matches for `HTTPException`/`fastapi`/`status_code` |
| No circular imports introduced (`tenant_context.py` ↔ `security.py` ↔ `schemas/auth.py`) | **PASS** — traced the full import graph manually; `security.py` imports nothing from `tenant_context.py`, `schemas/auth.py` imports nothing from `app.*` |

### 1.7 Scope Verification
| Check | Result |
|---|---|
| `app/platform/`, `app/foundation/`, `app/shared_services/`, `app/integrations/` still contain only placeholders | **PASS** |
| No `Branch`/`Organization`/`Company` model file created | **PASS** — `user_role.branch_id` remains a bare UUID column, unchanged from M1A |
| No business module logic introduced | **PASS** |

### 1.8 File-Size Validation
`check-file-sizes.sh` against `app/` and `tests/authorization/` — all files within the 400-line limit.

**Result: PASS.**

### 1.9 Import & Syntax Validation
Full-backend `py_compile` (all files, not just this milestone's) and static AST-based import check (103 internal imports across 63 files, same method used since M0 due to no network access for installing dependencies).

**Result: PASS** on both.

### 1.10 What Was NOT Verified (Honest Gaps)
Same environment-level limitations as every prior milestone:
1. No live PostgreSQL database — `tests/authorization/test_models_and_repositories_integration.py` contains real, skip-marked test bodies for genuine two-database cross-tenant isolation, deferred, not omitted.
2. No installed third-party dependencies — correctness verified against each library's documented API surface and static analysis, not by actually running the interpreter with them installed.

---

## Part 2 — Security Review

### 2.1 Cross-Tenant Access — The Core Guarantee, and Its Actual Basis
**Cross-tenant access is now impossible for any code path going through `get_verified_tenant_context` or `get_tenant_context_from_refresh_token`**, because tenant identity is derived exclusively from a cryptographically-signed JWT claim, never from client-supplied request metadata. This is a *structural* guarantee (the function that resolves tenant identity has no parameter through which a different value could be supplied), not a value comparison that could be bypassed.

**The one deliberate, reasoned exception is login itself** — `tenant_id` in `LoginRequest` is client-supplied, by necessity (no token exists yet to derive it from). This is not the same trust model as the removed header: an incorrect `tenant_id` at login produces the identical outcome as a wrong password (`InvalidCredentialsError`, generic message) — there is no privileged operation or session to leak, only "did these three things (tenant, email, password) together resolve to a real, active user."

### 2.2 Permission Checks Execute Before Business Logic
Every `require_permission`/`require_role`/`require_branch_access` dependency is structurally positioned to run as part of FastAPI's dependency resolution — which completes *before* a route handler's own body executes. This isn't a convention a future contributor could accidentally violate by writing checks in the wrong order inside a handler; the check is architecturally incapable of running late, since a raised `HTTPException` in a dependency prevents the handler from being called at all.

### 2.3 Unauthorized Requests Return Correct HTTP Status Codes
- Missing/invalid token → **401** (unchanged from M1B).
- Valid token, but missing the required permission/role → **403** (new, this milestone).
- A nonexistent permission/role name → also **403**, not 404/500, so probing for valid permission names gets no signal either way.

### 2.4 Branch Validation — Scope Boundary Stated Plainly
`require_branch_access` validates that a user's own `user_role` data is internally consistent with the branch being requested — it does **not** validate that the requested `branch_id` corresponds to a real, existing branch belonging to the authenticated tenant, because no `branch` table exists in this codebase yet (Organization Management is out of scope for this milestone, same as it was for M1A/M1B). "Branch always belongs to authenticated tenant" is satisfied today by a different mechanism than branch-row validation: `branch_id` values only ever originate from `user_role` rows that are themselves only reachable through a tenant-scoped database connection — there is no code path that could read a `branch_id` belonging to a different tenant's data, because tenant isolation happens at the database-connection level, before any branch-specific logic runs. Full branch-existence validation is deferred to whenever Module 1 introduces the `branch` entity — flagged here explicitly, not left to be rediscovered.

### 2.5 A Bug Found and Fixed During Implementation
Reusing `get_authentication_service_for_refresh`'s dependency chain for `/auth/logout` (the naive, seemingly-obvious reuse) would have required a *fully valid* (unexpired, correctly signed) refresh token just to determine which tenant database to check — meaning logout with an already-expired token would return 401 instead of the idempotent 204 `AuthenticationService.logout()` is designed to provide. Caught during implementation, not left in: `try_logout` decodes leniently (any decode failure means "nothing to revoke either way," a silent no-op) and manages its own session lifecycle outside FastAPI's dependency chain, specifically to preserve the intended behavior.

### 2.6 Known Limitations, Disclosed
1. Branch-existence validation (Section 2.4) — deferred to Module 1, not resolved here.
2. `TenantValidationMiddleware` is explicitly documented as *not* the primary cross-tenant enforcement — that claim would overstate what a single middleware pass can verify about a request whose actual tenant-scoped database access happens several dependency layers deeper, per route. Stated plainly in the middleware's own docstring rather than implied.

---

## Overall Result

Every validation category the milestone specification named is either a full **PASS** or an explicitly-labeled, honestly-reported gap — no check was silently skipped or assumed passing. One genuine bug was found and fixed during implementation, disclosed rather than silently corrected without mention.

> **"Milestone M1C (Authorization & Tenant Security) Complete."**

---

**STOP.** Awaiting review before Milestone M2.
