"""
AppUser service.

Traces to: Phase 4 Section 23.2. Orchestrates `AppUserRepository` calls
and enforces data-integrity rules that belong above the database layer
(e.g., surfacing a clear error before attempting a create that would
violate the unique email index, rather than letting a raw database
constraint violation propagate).

Explicitly NOT here (out of scope for this milestone): authentication,
password/credential handling, RBAC/permission checks. This service
manages identity records, not access.
"""

import uuid

from app.models.app_user import AppUser
from app.repositories.app_user import AppUserRepository
from app.schemas.app_user import AppUserCreate


class DuplicateEmailError(Exception):
    """Raised when creating an `AppUser` with an email already in use by
    an active (non-soft-deleted) user."""


class AppUserService:
    """Service layer for `AppUser`. Depends on an injected repository
    (Coding Standards Section 13) — never constructs its own."""

    def __init__(self, repository: AppUserRepository) -> None:
        self.repository = repository

    def create_user(self, data: AppUserCreate) -> AppUser:
        """
        Creates a new `AppUser`. Checks for an existing active user with
        the same email first, raising a clear application-level error —
        the database's own unique index (Phase 4 Section 23.2) is the
        final guarantee either way, but a pre-check gives a better error
        than a raw constraint violation.
        """
        existing = self.repository.get_by_email(data.email)
        if existing is not None:
            raise DuplicateEmailError(f"A user with email {data.email!r} already exists.")

        user = AppUser(name=data.name, email=data.email, status=data.status)
        return self.repository.add(user)

    def get_user(self, user_id: uuid.UUID) -> AppUser | None:
        return self.repository.get_by_id(user_id)

    def get_user_by_email(self, email: str) -> AppUser | None:
        return self.repository.get_by_email(email)

    def list_users(self, limit: int = 100, offset: int = 0) -> list[AppUser]:
        return self.repository.list_all(limit=limit, offset=offset)

    def deactivate_user(self, user_id: uuid.UUID, deleted_by: uuid.UUID | None = None) -> AppUser | None:
        """Soft-deletes a user. Not a business-rule-driven deactivation
        (e.g., not checking for open assignments before deactivating) —
        that kind of cross-module check belongs to whichever future
        module owns that rule, not the Identity Foundation itself."""
        user = self.repository.get_by_id(user_id)
        if user is None:
            return None
        return self.repository.soft_delete(user, deleted_by=deleted_by)
