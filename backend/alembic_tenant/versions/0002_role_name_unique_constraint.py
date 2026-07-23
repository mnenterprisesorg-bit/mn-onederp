"""role_name_unique_constraint

Revision ID: 0002
Revises: 0001
Create Date: 2026-07-19

Traces to: Phase 4 Database Architecture (Canonical Edition v1.2)
Section 23.3, CR-005 (Documentation Consistency Change Request).

A follow-up migration, not an edit to 0001 — per the migration-ledger
principle (Development Blueprint Section 21, Coding Standards Section
10): a migration already in the ledger is never retroactively rewritten,
even when the reason for a later change traces back to something that
migration originally got right (implementing the frozen spec exactly as
it stood, without an unstated constraint).
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0002"
down_revision: str | None = "0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_index(
        "ix_role_name_unique",
        "role",
        [sa.text("lower(name)")],
        unique=True,
        postgresql_where=sa.text("is_deleted = false"),
    )


def downgrade() -> None:
    op.drop_index("ix_role_name_unique", table_name="role")
