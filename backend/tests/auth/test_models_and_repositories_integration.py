"""
AuthCredential and UserSession integration test skeletons.

Traces to: Master Implementation Roadmap Section 7. Same reasoning as
Milestone M1A's `test_models_and_repositories_integration.py` — these
require a live PostgreSQL database (partial unique indexes,
`gen_random_uuid()` defaults) not available in this scaffolding
environment. Real test bodies, explicitly skip-marked, not silently
omitted.
"""

import pytest

pytestmark = pytest.mark.skip(
    reason="Requires a live PostgreSQL database (partial unique indexes, "
    "gen_random_uuid() defaults) — not available in this scaffolding "
    "environment. See module docstring."
)


class TestAuthCredentialModel:
    def test_user_provider_uniqueness_enforced(self) -> None:
        """Two AuthCredential rows for the same (user_id, auth_provider)
        should violate `ix_auth_credential_user_provider_unique`."""

    def test_credential_secret_nullable_for_sso_provider(self) -> None:
        """An `auth_provider = 'sso'` row with `credential_secret = NULL`
        must be accepted — only 'password' rows need a secret."""


class TestUserSessionModel:
    def test_no_is_deleted_column_exists(self) -> None:
        """Confirms the deliberate minimal-column design (Phase 4
        Section 23.7) — attempting to filter or set `is_deleted` on this
        model should fail at the ORM level (AttributeError), not
        silently no-op, since that would indicate the model accidentally
        gained a column it isn't supposed to have."""

    def test_revoked_session_excluded_by_get_valid_by_token_hash(self) -> None:
        """A session with `revoked_at` set should never be returned by
        `UserSessionRepository.get_valid_by_token_hash`, even if its
        `expires_at` is still in the future."""

    def test_expired_unrevoked_session_excluded(self) -> None:
        """A session with `expires_at` in the past should never be
        returned, even if `revoked_at` is NULL — expiry and revocation
        are independent exclusion conditions, both must be checked."""


class TestAuthCredentialRepository:
    def test_get_by_user_and_provider_excludes_soft_deleted(self) -> None:
        """A soft-deleted AuthCredential should not be returned — this
        table DOES use Tier 1's is_deleted, unlike UserSession."""
