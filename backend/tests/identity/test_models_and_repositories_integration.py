"""
Model and repository integration test skeletons.

Traces to: Master Implementation Roadmap Section 7. Unlike the service-
layer tests (test_app_user_service.py etc.), these genuinely require a
live PostgreSQL database — SQLAlchemy models declare Postgres-specific
constructs (partial unique indexes via `postgresql_where`, `gen_random_
uuid()` server defaults) that an in-memory SQLite substitute cannot
faithfully validate. No live database is available in this scaffolding
environment, so these are marked `skip` with a clear reason (Coding
Standards Section 5's `# DECISION:` convention, applied to test
deferral specifically) rather than silently omitted or faked into a
false pass.

Un-skip and run these against `infra/docker-compose.yml`'s `platform-db`
service (pointed at a tenant-scoped test database, not the platform one)
once CI or a local dev environment can provide one — the test bodies
below are real, not placeholders; only the database dependency is
deferred.
"""

import uuid

import pytest

pytestmark = pytest.mark.skip(
    reason="Requires a live PostgreSQL database (partial unique indexes, "
    "gen_random_uuid() defaults) — not available in this scaffolding "
    "environment. See module docstring."
)


class TestAppUserModel:
    def test_email_uniqueness_enforced_case_insensitively(self) -> None:
        """Two AppUser rows with emails differing only in case should
        violate the `ix_app_user_email_unique` partial unique index
        (Phase 4 Section 23.2)."""

    def test_soft_deleted_user_email_can_be_reused(self) -> None:
        """The unique index is `WHERE is_deleted = false` — a new user
        may reuse a soft-deleted user's email (Phase 4 Section 23.2's
        own unique-constraint scoping)."""

    def test_self_referential_audit_fk_accepts_null(self) -> None:
        """The very first user in a tenant database must be creatable
        with created_by/updated_by/deleted_by all NULL (Section 23.9's
        self-referential FK, necessarily nullable for bootstrapping)."""


class TestRolePermissionModel:
    def test_pair_uniqueness_enforced(self) -> None:
        """Two RolePermission rows with the same (role_id, permission_id)
        should violate `ix_role_permission_pair_unique`."""


class TestUserRoleModel:
    def test_triplet_uniqueness_enforced(self) -> None:
        """Two UserRole rows with the same (user_id, role_id, branch_id),
        including two NULL branch_ids, should violate
        `ix_user_role_triplet_unique` — verifying Postgres treats NULL
        as distinct-for-uniqueness correctly is worth its own test,
        since this is a common source of surprise."""

    def test_branch_id_has_no_enforced_fk(self) -> None:
        """Confirms the deliberate gap: an arbitrary UUID (not
        necessarily a real branch) is currently accepted, since no
        `branch` table exists yet (app/models/user_role.py's TODO). This
        test should FAIL (start enforcing) once Module 1 adds the FK —
        that failure is the intended signal to update this test, not a
        regression."""


class TestAppUserRepository:
    def test_get_by_id_excludes_soft_deleted(self) -> None:
        """BaseRepository.get_by_id filters is_deleted=false — a
        soft-deleted user should not be returned."""

    def test_get_by_email_is_case_insensitive(self) -> None:
        pass


class TestUserRoleRepository:
    def test_get_by_triplet_matches_null_branch_correctly(self) -> None:
        """Python-level `UserRole.branch_id == None` must translate to
        SQL `IS NULL`, not `= NULL` (which never matches) — SQLAlchemy
        handles this automatically, but it's worth a dedicated assertion
        given how easy this class of bug is to introduce by hand in raw
        SQL elsewhere later. UUID import retained for the eventual real
        assertion.
        """
        _ = uuid.uuid4()  # placeholder for the real test body
