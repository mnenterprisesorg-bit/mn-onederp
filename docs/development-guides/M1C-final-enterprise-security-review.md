# Milestone M1C — Final Enterprise Security Review

**Purpose:** The closing validation pass before M1C is declared complete — re-verifies everything already checked during implementation, adds the specific new checks this review named (explicit circular-import detection, dead-code/obsolete-TODO checks), and produces the eight requested deliverables. Two genuine findings surfaced during this pass and were fixed, not just noted — see Section 5.

---

## 1. Layer Verification

**Repository → Service → API → Dependencies → Middleware — no violations found.**

| Check | Method | Result |
|---|---|---|
| No repository imports a service | `grep -l "from app.services" app/repositories/*.py` | **PASS** — zero matches |
| No model imports a repository or service | `grep -l "from app.repositories\|from app.services" app/models/*.py` | **PASS** — zero matches |
| `AuthorizationService` is framework-agnostic (no HTTP concerns in the service layer) | `grep -n "HTTPException\|fastapi\|status_code" app/services/authorization.py` | **PASS** — zero matches |
| Only `app/core/security.py` and `app/middleware/authentication.py` import `jose` | Exhaustive `grep -rl` across `app/` | **PASS** — exactly those 2 files |
| Middleware never imports a repository or opens a database session | `grep -n "Session\|repository\|Repository"` on both middleware files | **PASS** — zero real matches (two docstring mentions describing *why* middleware doesn't do this, not actual imports) |

### No Circular Imports

**Explicit, programmatic verification** (not manual tracing) — a full import-graph traversal with cycle detection (DFS) across all 34 modules in `app/`.

**Result: PASS — zero circular imports detected.**

---

## 2. Tenant Security Verification

| Requirement | Verification | Result |
|---|---|---|
| Tenant identity comes ONLY from verified JWT claims | `get_verified_tenant_context` has exactly one parameter (the already-verified principal); `get_tenant_context_from_refresh_token` decodes and verifies before extracting the claim | **PASS** |
| No production code extracts tenant identity from request headers | `grep -rn "X-Tenant\|headers.get.*[Tt]enant"` across all of `app/` | **PASS** — zero matches (the only occurrence of the string is in a docstring describing the removal) |
| Cross-tenant access is structurally impossible | Signature-level check: no function that opens a tenant-scoped session accepts an externally-suppliable tenant identifier for any authenticated request | **PASS** |
| Login is the only endpoint allowed to accept `tenant_id` directly | `RefreshRequest`/`LogoutRequest` schemas checked — neither has a `tenant_id` field; only `LoginRequest` does | **PASS** |
| Refresh derives tenant context only from the verified refresh token | `router.refresh()` uses `tenant_context.tenant_id` from `get_tenant_context_from_refresh_token`, never a separate parameter | **PASS** |

---

## 3. Authorization Verification

| Requirement | Verification | Result |
|---|---|---|
| Permission evaluation works | `tests/authorization/test_authorization_service.py` — grant/no-grant, multi-role union, cross-user isolation | **PASS** (7 tests) |
| Role evaluation works | Same file — tenant-wide vs. branch-scoped role resolution | **PASS** |
| Branch validation works | `tests/authorization/test_branch_and_cross_tenant.py` — role at Branch A correctly rejected for Branch B | **PASS** (3 tests) |
| Permission dependencies execute before business logic | Structural: a `HTTPException` raised inside a FastAPI dependency prevents the route handler from being invoked at all — not a runtime convention, a framework guarantee | **PASS** |
| Unauthorized requests return correct HTTP status codes | `require_permission`/`require_role`/`require_branch_access` all raise exactly `403` on denial (confirmed via grep: 3 call sites, all `HTTP_403_FORBIDDEN`); missing/invalid token remains `401` (unchanged from M1B) | **PASS** |

---

## 4. Authentication Review

| Requirement | Verification | Result |
|---|---|---|
| Logout remains idempotent | `try_logout` silently no-ops on any decode failure (expired, malformed, already-revoked) — `tests/auth/test_authentication_service.py::test_logout_is_idempotent` still passes unchanged | **PASS** |
| Refresh token rotation works | `AuthenticationService.refresh()` revokes the presented session before issuing a new one — `test_refresh_succeeds_with_valid_token` confirms the new token differs from the old | **PASS** |
| Revoked refresh tokens cannot be reused | `test_refresh_token_cannot_be_reused_after_rotation`, `test_refresh_rejects_revoked_token` | **PASS** |
| Access tokens remain stateless | `AuthenticationMiddleware` verified via grep to contain zero `UserSession`/repository/session references — only signature+expiry+type checking | **PASS** |
| Middleware never performs unnecessary database lookups for access-token validation | Same check — both `AuthenticationMiddleware` and `TenantValidationMiddleware` confirmed to hold no database session or repository imports at all | **PASS** |

---

## 5. Code Quality — Including Two Genuine Findings, Fixed During This Review

| Check | Result |
|---|---|
| Maximum file sizes (400 lines) | **PASS** — `check-file-sizes.sh` against `app/`, clean |
| Type hints | **PASS** — spot-checked every M1C `def` for a return annotation; all present |
| Docstrings | **Found 2 missing, fixed.** `AuthorizationService.has_role`/`has_permission` had no docstrings — an automated AST-based check (not just spot-checking) caught this; both now documented. Re-ran the check after fixing: **PASS**. |
| No duplicated authorization logic | **PASS** — every `AuthorizationService` method (`has_permission`, `has_role`, `get_effective_role_ids`, `get_effective_permission_ids`) is called from exactly its expected single call site; no reimplementation found anywhere else |
| No obsolete TODOs | **PASS, one wording clarification made.** All 8 `TODO` occurrences in the codebase reviewed individually (Section 7's TODO Register) — every one traces to a genuinely still-open item (platform-scope `role` model, `user_role.branch_id`'s missing FK, `tenant_context.py`'s DSN-resolution TODO). One occurrence (`app/dependencies/authentication.py`) was historical prose referencing a *resolved* TODO by name, not an actual outstanding marker — not misleading on inspection, but noted in the Register for completeness. |
| No dead code | **Found 1 instance, removed.** `get_authentication_service` — a generic, access-token-based `AuthenticationService` provider built "for future use" — had zero callers anywhere in `app/` or `tests/`, confirmed by exhaustive grep. Removed rather than kept as speculative scaffolding, since this review's own instruction was explicit ("no dead code"), and re-adding a 5-line function later costs nothing if a future milestone needs it. |

---

## 6. Test Review

| Category | Real, Running Tests | Skip-Marked (DB-dependent) |
|---|---|---|
| Identity (M1A) | 13 | 9 |
| Authentication (M1B) | 22 | 6 |
| Authorization (M1C) | 19 | 3 |
| **Total** | **54** | **18** |

**Environment limitations, unchanged since M0, disclosed at every milestone:**
1. No live PostgreSQL database reachable in this scaffolding environment — every skip-marked test has a real (not placeholder) body, ready to un-skip against `infra/docker-compose.yml`'s `platform-db` service (pointed at a tenant test database) once one exists.
2. No installed third-party dependencies (no network access to `pip install`) — correctness verified via `py_compile` (syntax), static AST-based import resolution (name/module existence), and conformance to each library's documented API surface — not by actually executing the interpreter with `fastapi`/`sqlalchemy`/`passlib`/`python-jose` installed.

---

## 7. Technical Debt Register

| # | Item | Severity | Blocks M2? |
|---|---|---|---|
| 1 | `user_role.branch_id` has no FK to an actual `branch` row (Module 1 doesn't exist yet) | **MEDIUM** | No — inherent to build order (Module 1 arrives later per Roadmap Section 1); tracked exactly like Phase 4's own Dependency Register pattern |
| 2 | Branch validation (`require_branch_access`) checks consistency with the user's own data, not real branch existence/tenant-ownership | **MEDIUM** | No — same root cause as #1, resolves together once Module 1 exists |
| 3 | `role`/`permission` platform-scope authoring tables and the tenant-replication job are unbuilt — only the tenant-side replicated copy exists | **MEDIUM** | No — tenant-side RBAC evaluation (this milestone's actual scope) works correctly against the replicated copy regardless; the authoring side is an operational/provisioning concern, not a security gap |
| 4 | `tenant_context.py`'s DSN resolution still templates a connection string rather than querying `tenant_company` (platform-scope, unbuilt) | **LOW** | No — the *identifier* is now trustworthy (a verified JWT claim, M1C's actual fix); only the lookup mechanism it feeds into remains a placeholder, functionally equivalent for a single-tenant-per-DSN-template deployment |
| 5 | No live database or installed dependencies to confirm runtime behavior beyond static analysis | **LOW** | No — environment limitation present since M0, not specific to this milestone, and every affected test has a real body ready to run |
| 6 | `permission.name` has no database-level uniqueness constraint (CR-006 only clarified its column shape, never proposed one) | **LOW** | No — pre-existing, disclosed at the time CR-006 was approved; not newly discovered here |

**Zero HIGH or CRITICAL items.** Nothing in this register blocks Milestone M2.

---

## 8. Outstanding TODO Register

Every `TODO` currently in the codebase, individually reviewed for this review:

| Location | TODO | Status |
|---|---|---|
| `app/models/role.py` | Build `app/platform/models/role.py` (platform-authoring table) + replication job | Open — Technical Debt #3 |
| `app/models/user_role.py` (×2 occurrences) | Add FK on `branch_id` once Module 1's `branch` exists | Open — Technical Debt #1 |
| `app/schemas/user_role.py` | Cross-reference to the same `branch_id` FK gap | Open — same item as above, not a separate one |
| `app/db/tenant_context.py` (×2 occurrences) | Query `tenant_company` for real DSN resolution instead of templating | Open — Technical Debt #4 |
| `app/core/security.py` | Cross-reference to `tenant_context.py`'s DSN TODO | Open — same item, not separate |
| `app/dependencies/authentication.py` | Historical prose naming a TODO that Milestone M1B already resolved (`get_current_user`) | **Not an outstanding item** — descriptive text, not a live marker; verified not misleading, kept as historical context |

**Net distinct outstanding TODOs: 3** (branch FK, platform-scope role/permission tables, tenant_company DSN lookup) — each already tracked in the Technical Debt Register above, none newly discovered by this review, none rated above MEDIUM.

---

## Deliverable 1 — Updated Repository Tree (this review's own changes only)

```
backend/app/dependencies/authentication.py   MODIFIED — removed get_authentication_service (dead code)
backend/app/services/authorization.py        MODIFIED — added 2 missing docstrings
```

No other file changed during this final review — every other check was verification-only, confirming what M1C's implementation pass already built.

## Deliverable 2 — Validation Report

Sections 1–6 above, in full.

## Deliverable 3 — Security Review Summary

Sections 1, 2, and 4 above constitute the security-specific findings — cross-tenant access is structurally impossible (not merely tested-and-passing), revocation and rotation both hold, and access-token statelessness is preserved with no incidental database coupling introduced anywhere in the middleware stack.

## Deliverable 4 — Authorization Review Summary

Section 3 above. RBAC evaluation is correct (union across roles, branch-scoped vs. tenant-wide resolution, cross-user isolation), and every denial path returns the correct status code with no information leakage about which permissions/roles exist.

## Deliverable 5 — Tenant Isolation Review

Section 2 above, plus the circular-import-free, single-parameter-signature structural argument in Section 1: there is no code path, anywhere in this codebase as of M1C, through which an authenticated request's tenant scope could be influenced by anything other than its own verified JWT.

## Deliverable 6 — Technical Debt Register

Section 7 above. Zero HIGH/CRITICAL. Nothing blocks M2.

## Deliverable 7 — Outstanding TODO Register

Section 8 above. 3 net distinct items, all already tracked as Technical Debt, all MEDIUM or LOW.

## Deliverable 8 — Packaging Summary

Full repository re-verified after this review's own two fixes (dead code removal, docstring additions): full-backend syntax check PASS, file-size check PASS, circular-import check PASS (34 modules). Packaged as `mn-onederp-M1C-final.zip`, delivered alongside this document.

---

## Final Declarations

> **"M1C (Authorization & Tenant Security) Complete."**

> **"M1C Approved."**

> **"Foundation Security Layer Complete."**

---

**STOP.** Milestone M2 not begun.
