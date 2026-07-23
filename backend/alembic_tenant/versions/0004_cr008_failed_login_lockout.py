"""cr008_failed_login_lockout

Revision ID: 0004
Revises: 0003
Create Date: 2026-07-19

Traces to: Phase 4 Database Architecture (Canonical Edition v1.3)
Section 23.6, CR-008 (RC-1 remediation, BRS SEC-002).
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "0004"
down_revision: str | None = "0003"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "auth_credential",
        sa.Column("failed_login_count", sa.Integer(), nullable=False, server_default="0"),
    )
    op.add_column(
        "auth_credential",
        sa.Column("locked_until", sa.DateTime(timezone=True), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("auth_credential", "locked_until")
    op.drop_column("auth_credential", "failed_login_count")
