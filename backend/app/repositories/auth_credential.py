"""
AuthCredential repository.

Traces to: Phase 4 Section 23.6. Data access only — no password
verification logic here (that's PasswordService's job).
"""

import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.auth_credential import AuthCredential
from app.repositories.base import BaseRepository


class AuthCredentialRepository(BaseRepository[AuthCredential]):
    """Data access for `AuthCredential`."""

    model = AuthCredential

    def __init__(self, session: Session) -> None:
        super().__init__(session)

    def get_by_user_and_provider(
        self, user_id: uuid.UUID, auth_provider: str
    ) -> AuthCredential | None:
        """The lookup AuthenticationService.login() uses: does this user
        have a password credential at all?"""
        stmt = select(AuthCredential).where(
            AuthCredential.user_id == user_id,
            AuthCredential.auth_provider == auth_provider,
            AuthCredential.is_deleted.is_(False),
        )
        return self.session.execute(stmt).scalar_one_or_none()
