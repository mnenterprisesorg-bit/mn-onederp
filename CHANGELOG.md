# Changelog

All notable changes to this project are documented here. Format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/); versioning
follows `docs/enterprise-architecture/08-master-implementation-roadmap.md`
Section 9 once the first version tag lands.

## [CR-008] — SEC-002 Remediation: Password Policy & Failed-Login Lockout

### Added
- `PasswordPolicyService` — configurable minimum length and
  uppercase/lowercase/digit/special-character rules, enforced at the
  one path a password is ever set (`AuthenticationService.set_password`).
- `auth_credential.failed_login_count` / `.locked_until` (Phase 4
  Canonical Edition v1.3, migration `0004`) — failed-attempt tracking
  and configurable lockout, checked BEFORE password verification, reset
  on successful login, auto-expiring per a configurable duration (no
  manual unlock endpoint — time-based expiry is the only unlock
  mechanism in this CR's scope).
- Audit logging (structured, existing framework) for failed attempts,
  lockout, and auto-unlock — no new database table.
- `POST /auth/change-password` — self-service change, requires the
  current password, enforces the new one's policy.
- Real, running tests: 7 policy-validation tests (including one proving
  the policy is genuinely configurable, not just parameterized-looking),
  6 lockout tests (threshold, correct-password-still-rejected-while-
  locked, auto-expiry), 4 set/change-password tests.

### Fixed (found during implementation, not pre-planned)
- `failed_login_count`'s `server_default="0"` only applies at the
  database level — an in-memory-constructed `AuthCredential` (every
  fake/test object, and any object used before its first DB round-trip)
  would have had `failed_login_count=None`, crashing on the first
  `+= 1`. Added a matching Python-level `default=0` before this could
  surface as a runtime bug.
- Re-added `get_authentication_service` (removed as dead code during
  RC-1's own final review) — `/auth/change-password` is its first
  genuine caller; the original removal was correct when made, and
  re-adding it now is the expected evolution, not a reversal.

### Documentation
- Phase 4 Database Architecture Canonical Edition v1.3 (Section 23.6
  only) — CR-008's schema addition, plus a housekeeping correction
  retroactively documenting `credential_secret` (in code since M1B, but
  never previously in this document's own column list).
- `docs/enterprise-architecture/04d-database-architecture-cr-008.md`.

### Explicitly NOT implemented, per this CR's own scope
MFA, CAPTCHA, OTP, rate limiting (IP-based or otherwise) — none
requested, none built, confirmed via scope scan.

## [RC-1] — Foundation Readiness Review

### Audit findings and corrections (verification-only milestone)
- **HIGH severity, disclosed, not fixed this pass:** BRS SEC-002
  (password policy + failed-login lockout) is not implemented anywhere.
  Traced to a pre-existing spec gap (SRS never finalized the thresholds
  BRS deferred to it) — see the RC-1 report's Lead Finding.
- Fixed: 3 stale `Canonical Edition v1.1` citations
  (`app/models/app_user.py`, `app/models/mixins.py`,
  `app/models/user_role.py`) — their cited sections weren't touched by
  the v1.1→v1.2 CRs, but citing a superseded document version was a
  genuine inconsistency against the rest of the codebase.
- Reviewed and correctly triaged (not removed): 12 Identity Foundation
  service/DI methods with zero current callers — legitimate scaffolding
  for a data layer built ahead of its API layer, not dead code.
- Documented (not fixed — no defect): custom ASGI middleware sits
  outside FastAPI's own exception-handler scope; not currently
  exploitable (neither middleware raises), but noted for any future
  middleware added to this stack.
- Migration chain re-verified programmatically (head/root detection, not
  just visual inspection): exactly one head, one root, zero conflicts.
- Full cross-milestone documentation synchronization check against BRS
  Section 13 (all 7 SEC-* requirements), Development Blueprint Section
  9, SRS, and API Design — 6 of 7 confirmed matching implementation, 1
  gap (SEC-002, above).

### Deliverables
- `docs/development-guides/RC-1-foundation-readiness-review.md` —
  Architecture Audit, Security Audit, Database Audit, Documentation
  Synchronization Report, Technical Debt Register (9 items, 1 HIGH, 0
  CRITICAL, rest MEDIUM/LOW), Outstanding TODO Register (3 net items).

## [Milestone M1C] — Authorization & Tenant Security

### Final Enterprise Security Review (closing pass)
- Explicit programmatic circular-import check added (full DFS graph
  traversal, 34 modules) — zero cycles, verified not just argued.
- Two genuine findings caught and fixed, not just noted: removed
  `get_authentication_service` (zero callers anywhere — genuine dead
  code, not scaffolding); added two missing docstrings on
  `AuthorizationService.has_role`/`has_permission` (an AST-based check
  caught what manual review had missed).
- Technical Debt Register formalized: 6 items, zero HIGH/CRITICAL, none
  blocking M2. Outstanding TODO Register: 3 net distinct items, all
  already tracked as Technical Debt.
- Test count finalized: 54 real running tests + 18 skip-marked
  (DB-dependent) across Identity/Authentication/Authorization.


### Added
- `AuthorizationService` — RBAC/permission evaluation over M1A's
  existing `user_role`/`role_permission` data (no new schema).
- `require_permission`/`require_role`/`require_branch_access` —
  dependency-factory "permission decorators."
- `TenantValidationMiddleware` — defense-in-depth tenant-claim sanity
  check, explicitly documented as not the primary enforcement layer.
- Real, running tests: authorization/RBAC (role union across multiple
  assignments, branch scoping, user-isolation), permission dependency
  factories, branch validation, JWT tenant-claim mechanics (including a
  regression test confirming the removed header-based path stays
  removed). Skip-marked integration tests for true cross-tenant DB
  isolation.

### Changed — the core fix this milestone existed to make
- `app/db/tenant_context.py` — the `X-Tenant-Id` header placeholder
  (flagged insecure since M0) is REMOVED, not deprecated. Tenant
  identity now comes exclusively from verified JWT claims:
  `get_verified_tenant_context` (access token, standard path) and
  `get_tenant_context_from_refresh_token` (refresh token, for
  refresh/logout specifically).
- `LoginRequest` gains a required `tenant_id` field — login's one
  legitimate pre-token exception, reasoned through explicitly as a
  different trust model than the removed header (wrong value just fails
  to find the user, no session yet to leak).
- `app/dependencies/authentication.py` — `AuthenticationService`'s
  session provider split into three tenant-resolution-specific variants
  (login/refresh/logout each resolve tenant a different way).
- `app/dependencies/authorization.py`'s `get_current_user` now shares
  its tenant source with the identity check itself, closing the
  header/JWT tenant-mismatch gap that existed through M1B.

### Fixed (found during implementation, not pre-planned)
- Naively reusing the refresh-token-validation dependency chain for
  `/auth/logout` would have made an already-expired logout token return
  401 instead of the idempotent 204 it's designed to provide. Fixed with
  a dedicated `try_logout` that decodes leniently and silently no-ops on
  any decode failure, owning its own session lifecycle.

### Notes
- Organization/Company/Branch/Inventory/CRM/Finance/HR/Service/Portal/
  Engineer/AI/Workflow/Notifications/OfflineSync/Dashboard remain
  unimplemented — verified via scope scan.
- Branch validation checks consistency with the user's own `user_role`
  data, not an actual branch's existence (Module 1 doesn't exist yet) —
  disclosed in `require_branch_access`'s own docstring.

## [Milestone M1B] — Authentication Foundation

### Added
- `auth_credential`, `user_session` models (Phase 4 Section 23.6/23.7,
  "Conceptual Only" — completed at this milestone per Phase 4's own
  explicit anticipation). `credential_secret` and `revoked_at` columns
  added beyond the frozen minimal definitions, each flagged as a DECISION
  with justification in the model's own docstring, not silently invented.
- `PasswordService` — Argon2id preferred, bcrypt fallback, via passlib.
- `AuthenticationService` — login, refresh (with token rotation),
  logout; the single choke point every auth flow passes through.
- JWT access/refresh token distinction via a `token_type` claim
  (`app/core/security.py`, extending the M0 skeleton).
- `get_current_user` dependency — resolves the `get_current_principal`
  TODO open since Milestone M0.
- `/auth` API router: login, logout, refresh, current-user — first real
  content in `app/api/`. Dual support for JSON-body and httpOnly-cookie
  refresh tokens.
- `AuthenticationMiddleware` — first real content in `app/middleware/`.
- Migration `0003_authentication_foundation`, chained after `0002`.
- Real, running unit tests: password hashing, JWT mechanics, full
  login/refresh/logout service flow via fakes. Skip-marked integration
  tests for both new models, same pattern as M1A.

### Notes
- RBAC enforcement, permission evaluation, and tenant authorization are
  explicitly NOT implemented — verified via scope scan.
- Revocation is enforced at the refresh/logout layer, not via a
  per-access-token database check — a deliberate, documented tradeoff
  preserving JWT statelessness for access tokens. See
  `app/middleware/authentication.py`'s own docstring for the full
  reasoning.
- `tenant_context.py`'s tenant-identifier TODO remains open — "Tenant
  Authorization" was out of scope for this milestone too.

## [Milestone M1A — Documentation Synchronization] — Phase 4 Canonical v1.2

### Added
- Phase 4 Database Architecture Canonical Edition v1.2, applying CR-005,
  CR-006, CR-007 to Section 23.3 (`role`) and Section 23.4 (`permission`,
  `role_permission`) only. v1.1 archived unchanged, alongside v1.0.
- Alembic migration `0002_role_name_unique_constraint` — the one real
  schema change this synchronization required.

### Changed
- `app/models/role.py`: gained `ix_role_name_unique` (CR-005).
- `app/models/permission.py`, `app/models/role_permission.py`: comments
  updated from "inferred, flagged as gap" to "resolved, ratified by
  CR-006/CR-007" — no functional code changed, since both entities'
  M1A-time inferences already matched the now-clarified documentation.
- `app/services/role.py`, `app/repositories/role.py`,
  `app/services/permission.py`, `app/repositories/permission.py`:
  comments updated to reflect the new asymmetry — `role.name` now has a
  real database constraint, `permission.name` still doesn't (CR-006
  clarified columns only, not a uniqueness rule).

### Notes
- Two of three CRs required zero implementation change — confirmed via
  diff, not asserted.
- `docs/enterprise-architecture/04b-er-diagram-canonical-v1.1.md` is now
  known to be unsynchronized with v1.2, flagged in the docs index rather
  than fixed in this pass (out of this synchronization's scope).

## [Milestone M1A] — Identity Foundation

### Added
- Five Identity Foundation entities (`app_user`, `role`, `permission`,
  `role_permission`, `user_role` — Phase 4 Sections 23.2-23.5): SQLAlchemy
  models, Pydantic schemas, repository layer (generic base + per-entity),
  service layer (data lifecycle, no auth/RBAC logic), dependency
  injection registration.
- `alembic_tenant/` — the tenant-scope migration environment (parallel to
  M0's platform-scope `alembic/`), plus migration `0001_identity_foundation`.
- Unit tests: real, running service-layer tests via fake repositories;
  explicitly `skip`-marked model/repository integration tests pending a
  live database.
- Validation Report and TODO Summary (`docs/development-guides/`).

### Changed
- `app/core/security.py`, `alembic/env.py`: TODO comments updated to
  reflect that `app_user` now exists — authentication wiring itself
  remains deferred, by this milestone's own explicit scope, not by a
  missing model anymore.
- Five `README.md` placeholders from the repository-hardening pass
  (`app/models/`, `schemas/`, `repositories/`, `services/`, `dependencies/`)
  updated to describe what's now actually there.

### Notes
- Three genuine specification gaps found in frozen Phase 4 Section 23
  during implementation (`role.name` uniqueness, `permission`'s column
  shape, `role_permission`'s column shape) — flagged as Change Request
  candidates, not resolved by editing Phase 4. See the TODO Summary.
- No Login API, JWT authentication, RBAC dependencies, or any other
  out-of-scope functionality was implemented — verified via scope scan,
  see the Validation Report.

## [Unreleased]

### Added
- Repository hardening: full enterprise folder taxonomy across
  `backend/`, `frontend/`, `infra/`, `docs/`, plus `tools/`, `.github/`,
  `.vscode/`.
- Five Architecture Decision Records (`docs/adr/`): Riverpod state
  management, database-per-tenant architecture, tenant context
  resolution, offline synchronization strategy, cross-cutting platform
  services build order.
- Repository governance documents: `CONTRIBUTING.md`,
  `CODE_OF_CONDUCT.md`, `SECURITY.md`, this `CHANGELOG.md`, `LICENSE`,
  `.editorconfig`, `.gitattributes`.
- `docs/` subdirectories for API/database/deployment documentation,
  release notes, and development guides (all reserved, empty pending
  real content).
- `tools/` placeholders for database backup/restore, seeding, migration
  orchestration across tenant databases, and QR/barcode generation.
- `.github/` scaffolding: issue templates, PR template, CODEOWNERS
  (workflow content deliberately not added in this pass).

### Notes
- This pass is repository hardening and preparation only — no business
  modules, business logic, API operations, or database entities were
  added. Milestone M0's own scope (framework scaffolding) remains
  unchanged in substance; this pass organizes and documents around it.

## [Milestone M0] — Cross-Cutting Platform Foundation (scaffolding)

### Added
- Monorepo structure: `backend/`, `frontend/`, `infra/`, `docs/`.
- Backend (FastAPI): configuration, structured logging, JWT
  authentication mechanism (skeleton), tenant-context resolution
  (skeleton), dependency injection foundation, Alembic migration setup,
  Docker development environment, ruff/black/mypy enforcing Coding
  Standards limits, framework-level smoke tests.
- Frontend (Flutter): one workspace, three build targets (Back Office,
  Engineer App, Customer Portal as Flutter Web) per the frozen
  Development Blueprint; Riverpod-based DI foundation, typed API client
  with error-category mapping, offline sync engine skeleton, bootstrap-
  only entry points per target.
- Infrastructure: `docker-compose.yml` local dev environment, CI
  pipeline skeleton with dual SaaS/On-Premise build stubs, file-size
  enforcement script.
- `docs/enterprise-architecture/`: all nine frozen planning documents
  plus the Enterprise ER Diagram (Canonical Edition v1.1) and the four
  Database Architecture Change Requests, copied in and indexed.

### Known limitations (tracked, not hidden)
- `tenant_context.py`'s tenant identifier extraction reads a client-
  supplied header — a placeholder, not production-secure. See
  `docs/adr/ADR-003-tenant-context-resolution.md`.
- `security.py`'s current-user resolution returns token claims only, not
  a real `app_user` lookup — deferred to the Cross-Cutting Platform
  Foundation entity-model milestone.
