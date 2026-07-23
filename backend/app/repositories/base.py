"""
Generic base repository.

Traces to: Coding Standards Section 1 ("No direct database access
outside the service/repository layer"), Section 4 ("No duplicated
logic"). One implementation of common CRUD operations, reused by every
entity-specific repository in this milestone rather than each
reimplementing get/create/soft-delete independently.
"""

import uuid
from typing import Generic, TypeVar

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.base import TenantBase

ModelT = TypeVar("ModelT", bound=TenantBase)


class BaseRepository(Generic[ModelT]):
    """
    Data-access layer for one model. Holds no business logic — every
    method here is a direct, undecorated database operation. Business
    rules (e.g., "email must be unique before create") belong in the
    service layer, which composes repository calls (Coding Standards
    Section 1).

    Constructed with an injected session (Coding Standards Section 13) —
    never constructs its own.
    """

    model: type[ModelT]

    def __init__(self, session: Session) -> None:
        self.session = session

    def get_by_id(self, entity_id: uuid.UUID) -> ModelT | None:
        """Returns the entity, or None if it doesn't exist or is
        soft-deleted. Soft-deleted rows are never returned by this
        method — callers needing deleted rows use a dedicated method,
        none of which exist yet in this milestone (not needed)."""
        stmt = select(self.model).where(
            self.model.id == entity_id, self.model.is_deleted.is_(False)
        )
        return self.session.execute(stmt).scalar_one_or_none()

    def list_all(self, limit: int = 100, offset: int = 0) -> list[ModelT]:
        """Unfiltered list beyond soft-delete exclusion — module-specific
        filtering (by role, by branch, etc.) belongs in each entity's own
        repository, not here (Coding Standards Section 4)."""
        stmt = (
            select(self.model)
            .where(self.model.is_deleted.is_(False))
            .limit(limit)
            .offset(offset)
        )
        return list(self.session.execute(stmt).scalars().all())

    def add(self, entity: ModelT) -> ModelT:
        """Adds a new entity to the session and flushes to obtain its
        generated ID. Does NOT commit — commit boundaries belong to the
        caller (typically the service layer, or the request lifecycle),
        not the repository."""
        self.session.add(entity)
        self.session.flush()
        return entity

    def soft_delete(self, entity: ModelT, deleted_by: uuid.UUID | None = None) -> ModelT:
        """Sets is_deleted=true and deleted_by/deleted_at — never issues
        a physical DELETE, per Phase 4's soft-delete-only design."""
        from datetime import UTC, datetime

        entity.is_deleted = True
        entity.deleted_by = deleted_by
        entity.deleted_at = datetime.now(UTC)
        self.session.flush()
        return entity
