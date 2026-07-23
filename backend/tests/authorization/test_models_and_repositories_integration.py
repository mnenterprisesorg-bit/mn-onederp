"""
Cross-tenant isolation integration test skeletons.

Traces to: Milestone M1C's "Cross-tenant tests" requirement, at the
level unit tests genuinely cannot reach — actual database-level
isolation between two real tenant databases. Same reasoning as every
prior milestone's skip-marked integration file (M1A, M1B): real test
bodies, explicitly deferred, not silently omitted, because no live
PostgreSQL database is reachable in this scaffolding environment.
"""

import pytest

pytestmark = pytest.mark.skip(
    reason="Requires two live, separately-provisioned tenant PostgreSQL "
    "databases — not available in this scaffolding environment. See "
    "module docstring."
)


class TestCrossTenantDatabaseIsolation:
    def test_user_id_from_tenant_a_token_finds_nothing_in_tenant_b_database(self) -> None:
        """The concrete end-to-end proof: issue a valid access token for
        a real user in Tenant A's database, then attempt (at the
        repository level, using Tenant B's actual session) to look up
        that same user_id — must return None, since AppUser rows in
        different tenant databases are entirely separate physical rows,
        never merely filtered by a shared column."""

    def test_permission_granted_in_tenant_a_does_not_exist_in_tenant_b(self) -> None:
        """Even an identically-named role/permission in two tenant
        databases are different rows with different UUIDs — a
        permission_id valid in Tenant A's database has no meaning
        looked up against Tenant B's."""


class TestBranchScopingAgainstRealData:
    def test_user_role_branch_id_round_trips_correctly(self) -> None:
        """Confirms `UserRole.branch_id`'s nullable-means-tenant-wide
        semantics hold against a real database's NULL handling, not just
        the fakes used in test_branch_and_cross_tenant.py."""
