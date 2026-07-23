"""
Tenant-scope Alembic migration environment.

Traces to: Phase 4 Database Architecture Section 1.1 (tenant-scope
entities live in one database per tenant), Development Blueprint Section
21 (migration-ledger versioning), and this milestone's own scope (the
first tenant-scope entity models this codebase has — Identity
Foundation).

DECISION: unlike the platform-scope environment (`alembic/env.py`,
built at Milestone M0, targeting a single fixed database), this
environment must run against MANY databases — once per tenant, per ADR-002
(database-per-tenant). Alembic itself has no native concept of "run this
against N databases"; that orchestration is `tools/migration_helper/`'s
job (a placeholder reserved for exactly this at the repository-hardening
pass). This environment is the single-database primitive that orchestrator
will eventually invoke once per tenant DSN — it is NOT itself the
orchestrator.

For this milestone, the target database is read from the
`TENANT_DATABASE_URL` environment variable (falling back to the settings'
DSN template with a `local` placeholder tenant_id for local development
against a single test tenant database) — running this environment IS how
one tenant's database gets migrated; running it N times with N different
`TENANT_DATABASE_URL` values is how all tenants get migrated, until
`tools/migration_helper/` automates that loop.
"""

import os
from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool

from app.core.config import get_settings
from app.db.base import TenantBase

# Import every tenant-scope model so it registers on TenantBase.metadata —
# required for Alembic's autogenerate to see them. Add each new module's
# models here as they're built; this is the one place a contributor must
# remember to update (Coding Standards Section 1 principle, applied to
# migration wiring specifically).
from app.models.app_user import AppUser  # noqa: F401
from app.models.auth_credential import AuthCredential  # noqa: F401
from app.models.permission import Permission  # noqa: F401
from app.models.role import Role  # noqa: F401
from app.models.role_permission import RolePermission  # noqa: F401
from app.models.user_role import UserRole  # noqa: F401
from app.models.user_session import UserSession  # noqa: F401

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = TenantBase.metadata

settings = get_settings()
tenant_url = os.environ.get("TENANT_DATABASE_URL") or settings.tenant_database_dsn_template.format(
    tenant_id="local"
)
config.set_main_option("sqlalchemy.url", tenant_url)


def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    connectable = engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(connection=connection, target_metadata=target_metadata)
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
