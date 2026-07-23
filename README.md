# MN OneERP

AI-powered enterprise ERP + Infrastructure Management Platform. See
[`docs/enterprise-architecture/`](docs/enterprise-architecture/README.md)
for the frozen Enterprise Architecture Package (Vision through Coding
Standards & AI Code Generation Rules) — the single source of truth every
line of code in this repository must trace back to.

## Current status: **RC-1's HIGH finding (SEC-002) resolved via CR-008** — Foundation Approved for Milestone M2

Per Master Implementation Roadmap Section 1. Password strength policy
and failed-login lockout are now implemented and governed by Phase 4
Database Architecture **Canonical Edition v1.3** — see
`docs/development-guides/CR-008-implementation-and-rc1-reaudit.md` for
the full implementation report and SEC-002 re-audit, confirmed item by
item. No CRITICAL, HIGH, or unresolved MEDIUM security item remains
open against the Foundation. Milestone M2 (the first business module)
has not begun.

## Repository structure (monorepo — Development Blueprint Section 2)

```
mn-onederp/
├── backend/    FastAPI application — see backend/README.md
├── frontend/   Flutter workspace, three build targets — see frontend/README.md
├── infra/      Docker, CI/CD, deployment, monitoring, backup/restore — see infra/*/README.md
├── tools/      Dev utilities (backup, restore, seeding, migration orchestration, QR generation) — placeholders, see tools/README.md
├── docs/
│   ├── enterprise-architecture/   the frozen planning package (single source of truth)
│   ├── adr/                       implementation-level Architecture Decision Records
│   ├── api/ database/ deployment/ release-notes/ changelog/ development-guides/   reserved for generated/operational docs
├── .github/    issue/PR templates, CODEOWNERS (workflow content not yet added — see .github/workflows/README.md)
└── .vscode/    shared editor settings
```

Two folders in `backend/app/` and `frontend/` intentionally have a
naming overlap with folders added in this repository-hardening pass
(e.g. `backend/app/security/` alongside the already-working
`backend/app/core/security.py`) — each overlap is flagged explicitly in
that folder's own `README.md` rather than silently resolved by moving
reviewed Milestone M0 code.

## Quickstart

```bash
git clone <repo-url> && cd mn-onederp
cp backend/.env.example backend/.env   # edit JWT_SECRET_KEY at minimum
docker compose -f infra/docker-compose.yml up --build
# backend now serving on http://localhost:8000 — GET /healthz to confirm
```

Frontend setup requires the Flutter SDK locally — see `frontend/README.md`.

## Contributing

See `CONTRIBUTING.md` for the full workflow. In short: every contributor
— human or AI — follows
[`docs/enterprise-architecture/09-coding-standards.md`](docs/enterprise-architecture/09-coding-standards.md)
without exception. Every business-rule implementation cites its
`BR-###`/`SRS-LOGIC-###` ID; no module reaches into another module's
internals beyond its public service interface; the tenant-context
utility is the *only* sanctioned way to obtain a database session
(Coding Standards Section 9 — the highest-priority rule in that document).

Module build order follows Master Implementation Roadmap Section 1 —
Notification Engine and Approval Workflow Engine are built early,
deliberately, as shared foundation services every later module depends on
(reasoning: `docs/adr/ADR-005-cross-cutting-platform-services.md`).

See also `CODE_OF_CONDUCT.md`, `SECURITY.md`, and `CHANGELOG.md`.
