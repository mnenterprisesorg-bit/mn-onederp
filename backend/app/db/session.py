"""
Database session factories.

Traces to: Phase 4 Section 1.1 (two scopes), Development Blueprint Section
13 (DI rules — sessions are constructed here and *injected* into services,
never self-instantiated inside a service), Coding Standards Section 13.

Framework scaffolding only.
"""

from collections.abc import Generator
from functools import lru_cache

from sqlalchemy import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import get_settings


@lru_cache
def get_platform_engine() -> Engine:
    """One engine for the single shared platform database — created once
    per process, per SQLAlchemy's own recommended pattern."""
    settings = get_settings()
    return create_engine(settings.platform_database_url, pool_pre_ping=True)


def get_platform_session() -> Generator[Session, None, None]:
    """
    FastAPI dependency yielding a platform-scope session. Used only by
    platform-level operations (Module 18's platform-scope tables, tenant
    provisioning) — never by a tenant-scoped request.
    """
    engine = get_platform_engine()
    session_factory = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    session = session_factory()
    try:
        yield session
    finally:
        session.close()


# --- Tenant-scope session construction -------------------------------
# DECISION: unlike the platform engine (one per process), a tenant engine
# cannot be a single module-level singleton — which engine to use depends
# on which tenant the current request is scoped to, which isn't known until
# request time. Building and caching one engine per tenant (keyed by
# tenant_id) is the standard pattern; the actual tenant-DSN resolution logic
# lives in tenant_context.py, kept separate from engine caching itself so
# each concern stays independently testable (Coding Standards Section 4).

_tenant_engine_cache: dict[str, Engine] = {}


def get_tenant_engine(tenant_id: str, dsn: str) -> Engine:
    """
    Returns a cached engine for the given tenant, creating one on first
    use. `dsn` is provided by the caller (tenant_context.py resolves it) —
    this function's only job is engine caching, not DSN resolution, per
    the single-responsibility principle (Coding Standards Section 4).
    """
    if tenant_id not in _tenant_engine_cache:
        _tenant_engine_cache[tenant_id] = create_engine(dsn, pool_pre_ping=True)
    return _tenant_engine_cache[tenant_id]


def build_tenant_session(tenant_id: str, dsn: str) -> Session:
    """Constructs a new session against the given tenant's database. Called
    by the tenant-context dependency (tenant_context.py) — never called
    directly from a router or service."""
    engine = get_tenant_engine(tenant_id, dsn)
    session_factory = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    return session_factory()
