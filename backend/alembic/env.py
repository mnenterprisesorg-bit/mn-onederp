"""
Platform-scope Alembic migration environment.

Traces to: Development Blueprint Section 21 (Versioning Strategy — "the
sequential migration-ledger approach already established in Phase 4").

DECISION: Phase 4's two-scope model (Section 1.1) means migrations
genuinely come in two families — platform-scope (one database, run once,
this environment) and tenant-scope (one schema, run once per tenant
database). The tenant-scope environment referenced as deferred when this
file was first written now exists — see `alembic_tenant/env.py`,
built at Milestone M1A (Identity Foundation), the first pass to introduce
tenant-scope entity models.
"""

from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool

from app.core.config import get_settings
from app.db.base import PlatformBase

config = context.config
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Target metadata for autogenerate — platform scope only, per this file's
# module docstring. Import Cross-Cutting Foundation platform-scope models
# here once they exist, e.g.:
#   from app.platform.models import TenantCompany, PlatformAdminUser  # noqa: F401
target_metadata = PlatformBase.metadata

settings = get_settings()
config.set_main_option("sqlalchemy.url", settings.platform_database_url)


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
