# Migration Helper

Will run Alembic migrations across every tenant database in sequence
(ADR-002: migrations are per-tenant-database, not global) — a thin
orchestration wrapper around Alembic itself, which only knows how to
migrate one database at a time. See `backend/alembic/env.py`'s own module
docstring for the same point made from the schema side.

Not implemented — placeholder only.
