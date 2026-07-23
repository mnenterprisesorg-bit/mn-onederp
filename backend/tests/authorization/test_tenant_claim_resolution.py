"""
JWT tenant claim resolution tests.

Traces to: Milestone M1C validation requirements — "JWT tenant claim
tests," and the security requirement "JWT tenant claims are trusted...
Client-controlled tenant headers are never trusted in production
authentication flow." These tests verify the actual mechanism this
milestone's core fix depends on.
"""

import inspect
from datetime import UTC, datetime, timedelta

import pytest
from fastapi import HTTPException
from jose import jwt

from app.core.security import AuthenticatedPrincipal, create_access_token, decode_token
from app.db.tenant_context import get_verified_tenant_context


def test_verified_tenant_context_derives_from_principal_tenant_id() -> None:
    """The dependency itself: given a principal (already verified by
    get_current_principal upstream), the tenant context must carry
    exactly that principal's tenant_id — not derive it from anywhere
    else."""
    principal = AuthenticatedPrincipal(subject="user-123", tenant_id="tenant-abc", claims={})
    context = get_verified_tenant_context(principal)
    assert context.tenant_id == "tenant-abc"


def test_no_header_based_tenant_extraction_function_exists() -> None:
    """
    Confirms the Milestone M0 placeholder (`X-Tenant-Id` header
    extraction) was actually REMOVED, not merely superseded alongside a
    still-present insecure path. Inspects the module's own source for
    the specific function name that used to perform header extraction —
    a regression here would mean the insecure path silently came back.
    """
    import app.db.tenant_context as tenant_context_module

    module_source = inspect.getsource(tenant_context_module)
    assert "_extract_tenant_identifier" not in module_source
    assert "X-Tenant-Id" not in module_source
    assert 'request.headers.get("X-Tenant-Id"' not in module_source


def test_access_token_tenant_claim_survives_roundtrip() -> None:
    """An access token issued for one tenant decodes back to that exact
    tenant — the claim this milestone's entire trust model rests on."""
    token = create_access_token(subject="user-123", tenant_id="tenant-xyz")
    payload = decode_token(token, expected_type="access")
    assert payload["tenant_id"] == "tenant-xyz"


def test_tenant_claim_cannot_be_forged_without_the_signing_secret() -> None:
    """A token claiming a different tenant, but signed with the wrong
    secret, must fail verification entirely — confirming tenant identity
    is cryptographically bound, not just structurally present in the
    payload where a client could edit it."""
    forged_payload = {
        "sub": "attacker-controlled-subject",
        "tenant_id": "victim-tenant",
        "token_type": "access",
        "iat": datetime.now(UTC),
        "exp": datetime.now(UTC) + timedelta(minutes=60),
    }
    forged_token = jwt.encode(forged_payload, "guessed-or-wrong-secret", algorithm="HS256")

    with pytest.raises(HTTPException) as exc_info:
        decode_token(forged_token, expected_type="access")
    assert exc_info.value.status_code == 401
