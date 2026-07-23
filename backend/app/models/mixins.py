"""
Tier 1 audit column mixin.

Traces to: Phase 4 Database Architecture (Canonical Edition v1.2) Section
5 — "Tier 1 (mutable business entities) — the full 7-column set." All
five Identity Foundation entities (`app_user`, `role`, `permission`,
`role_permission`, `user_role`) are Tier 1 (Sections 23.2-23.5).

DECISION: Phase 4 Section 23.9 states every `created_by`/`updated_by`/
`deleted_by` column "now resolves to `app_user(id)` — a real foreign
key." Applied here as a real, nullable, self-referential FK on `app_user`
itself and a real FK to `app_user.id` on every other Tier 1 model in this
module. Nullable because the very first user in a tenant database cannot
have been created by an already-existing user — this is standard practice
for self-referential audit columns, not a deviation from the frozen
design.

One shared mixin, not five copies of the same seven columns — Coding
Standards Section 1 ("No duplicated logic").
"""

import uuid
from datetime import datetime

from sqlalchemy import Boolean, DateTime, ForeignKey, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, declared_attr, mapped_column


class Tier1AuditMixin:
    """Mixin providing the standard Tier 1 seven-column audit set. Applied
    to every model in this module via multiple inheritance — see each
    model file for usage."""

    @declared_attr
    def created_by(cls) -> Mapped[uuid.UUID | None]:  # noqa: N805
        return mapped_column(UUID(as_uuid=True), ForeignKey("app_user.id"), nullable=True)

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )

    @declared_attr
    def updated_by(cls) -> Mapped[uuid.UUID | None]:  # noqa: N805
        return mapped_column(UUID(as_uuid=True), ForeignKey("app_user.id"), nullable=True)

    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False
    )

    is_deleted: Mapped[bool] = mapped_column(Boolean, server_default="false", nullable=False)

    @declared_attr
    def deleted_by(cls) -> Mapped[uuid.UUID | None]:  # noqa: N805
        return mapped_column(UUID(as_uuid=True), ForeignKey("app_user.id"), nullable=True)

    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
