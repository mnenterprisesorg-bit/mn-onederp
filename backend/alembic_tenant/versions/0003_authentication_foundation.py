"""authentication_foundation

Revision ID: 0003
Revises: 0002
Create Date: 2026-07-19

Traces to: Phase 4 Database Architecture (Canonical Edition v1.2)
Sections 23.6 (auth_credential) and 23.7 (user_session) — Milestone M1B,
Authentication Foundation. Both entities were frozen as "Conceptual
Only" specifically anticipating completion at this milestone (see
app/models/auth_credential.py and app/models/user_session.py's own
docstrings for the exact frozen text and the DECISIONs made completing
each).

Creation order: auth_credential and user_session both depend only on
app_user (already created in migration 0001) — no interdependency
between the two, so order between them doesn't matter; auth_credential
first for readability (it's referenced conceptually before session
tracking in the login flow).
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "0003"
down_revision: str | None = "0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    # --- auth_credential (Phase 4 Section 23.6) -----------------------
    op.create_table(
        "auth_credential",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("app_user.id"), nullable=False),
        sa.Column("auth_provider", sa.String(30), nullable=False),
        sa.Column("provider_ref", sa.String(255), nullable=True),
        sa.Column("credential_secret", sa.String(255), nullable=True),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("app_user.id"), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.Column("updated_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("app_user.id"), nullable=True),
        sa.Column(
            "updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.Column("is_deleted", sa.Boolean(), nullable=False, server_default="false"),
        sa.Column("deleted_by", postgresql.UUID(as_uuid=True), sa.ForeignKey("app_user.id"), nullable=True),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index(
        "ix_auth_credential_user_provider_unique",
        "auth_credential",
        ["user_id", "auth_provider"],
        unique=True,
        postgresql_where=sa.text("is_deleted = false"),
    )

    # --- user_session (Phase 4 Section 23.7) --------------------------
    # Deliberately NOT the Tier 1 seven-column set — see
    # app/models/user_session.py's own DECISION on why this table's
    # column set is minimal by Phase 4's own original design.
    op.create_table(
        "user_session",
        sa.Column(
            "id",
            postgresql.UUID(as_uuid=True),
            primary_key=True,
            server_default=sa.text("gen_random_uuid()"),
        ),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), sa.ForeignKey("app_user.id"), nullable=False),
        sa.Column("token_hash", sa.String(255), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()
        ),
        sa.Column("revoked_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_user_session_token_hash", "user_session", ["token_hash"])
    op.create_index("ix_user_session_user_id", "user_session", ["user_id"])


def downgrade() -> None:
    op.drop_index("ix_user_session_user_id", table_name="user_session")
    op.drop_index("ix_user_session_token_hash", table_name="user_session")
    op.drop_table("user_session")
    op.drop_index("ix_auth_credential_user_provider_unique", table_name="auth_credential")
    op.drop_table("auth_credential")
