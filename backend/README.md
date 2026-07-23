# MN OneERP — Backend

FastAPI backend. This is the **Milestone M0 skeleton only** — see
`/docs/enterprise-architecture/` at the repository root for the frozen
Enterprise Architecture Package that governs everything built on top of it.

## What's here (M0 scope)

- `app/core/` — configuration, logging, authentication mechanism, DI re-exports
- `app/db/` — session factories and tenant-context resolution (Platform + Tenant scopes, Phase 4 Section 1.1)
- `app/models/`, `app/schemas/`, `app/repositories/`, `app/services/`, `app/dependencies/` — populated at Milestone M1A (Identity Foundation: `app_user`, `role`, `permission`, `role_permission`, `user_role`) and Milestone M1B (Authentication Foundation: `auth_credential`, `user_session`, password hashing, JWT login/refresh/logout); see each folder's own README
- `app/api/auth/` — the Login/Logout/Refresh/Current-User endpoints (Milestone M1B) — the first real content in `app/api/`
- `app/middleware/authentication.py` — request-wide token verification (Milestone M1B)
- `app/platform/`, `app/foundation/`, `app/shared_services/`, `app/integrations/` — still empty, reserved for later milestones
- `app/main.py` — application bootstrap: logging, CORS, request correlation IDs, the single top-level exception boundary, and a `/healthz` check. **No business module routers are mounted yet.**
- `alembic/` — platform-scope migration runner (M0)
- `alembic_tenant/` — tenant-scope migration runner (M1A) — run once per tenant database (`TENANT_DATABASE_URL` env var), not a multi-tenant orchestrator itself; see its `env.py` docstring and `tools/migration_helper/`
- `tests/` — framework-level smoke tests only

## What's deliberately NOT here yet

Per Milestone M0's original scope: no business modules beyond
Authentication/Authorization (M1B/M1C) exist yet. Both TODOs originally
flagged at M0 are now resolved: `app/core/security.py`'s current-user
lookup (M1B, `get_current_user`) and `app/db/tenant_context.py`'s
header-based tenant extraction (M1C — replaced entirely with verified
JWT claim resolution; the header-based function was removed, not just
superseded, see `tests/authorization/test_tenant_claim_resolution.py`'s
own regression test confirming this).

One narrower gap remains, disclosed rather than hidden: `user_role.
branch_id` still has no FK to an actual `branch` row (Module 1 doesn't
exist), so branch validation (M1C) checks consistency with the user's
own role data, not against a real branch's existence/tenant-ownership —
see `app/dependencies/authorization.py`'s `require_branch_access` for
the full reasoning.

## Running locally

```bash
cp .env.example .env          # then edit JWT_SECRET_KEY at minimum
docker compose up --build     # from the repository root, see /infra
```

Or without Docker:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
uvicorn app.main:app --reload
```

## Coding Standards

Every contributor — human or AI — follows
`/docs/enterprise-architecture/09-coding-standards.md` without exception.
`pyproject.toml`'s `[tool.ruff]`/`[tool.black]`/`[tool.mypy]` sections
encode what's mechanically enforceable from that document; the rest
(module isolation, traceability comments, dependency injection) is
enforced at code review.

## A note on folder naming vs. the requested enterprise taxonomy

This repository-hardening pass added the full requested folder taxonomy
(`api/`, `models/`, `schemas/`, `services/`, `repositories/`,
`dependencies/`, `middleware/`, `security/`, `events/`, `workers/`,
`utils/`, `scripts/`, `requirements/`). Two names map to something that
already existed from Milestone M0, flagged here rather than silently
duplicated or silently renamed:

- **"migrations/"** → this codebase's migration tooling is Alembic, which
  requires its working directory be named `alembic/` (already present,
  populated with a real, working migration environment at M0). No
  separate empty `migrations/` folder was created alongside it, to avoid
  two folders claiming the same job.
- **"dependencies/" and "security/"** → both now exist as empty,
  reserved folders (see their own `README.md`) for *module-specific*
  future additions. The framework-level mechanisms already built and
  reviewed at M0 (JWT handling, tenant-context resolution) remain in
  `app/core/security.py` and `app/core/dependencies.py`/`app/db/` —
  moving reviewed M0 code was treated as a refactor decision, not a
  folder-verification task, and left for an explicit future call.
