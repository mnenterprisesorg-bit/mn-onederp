"""
JWT token mechanics tests.

Traces to: Milestone M1B security requirements — separate access/refresh
tokens, configurable expiration, no hardcoded secrets. Genuine, running
tests — token encode/decode is pure cryptography, no database needed.
"""

from datetime import UTC, datetime, timedelta

import pytest
from fastapi import HTTPException
from jose import jwt

from app.core.config import get_settings
from app.core.security import create_access_token, create_refresh_token, decode_token


def test_access_token_roundtrip() -> None:
    token = create_access_token(subject="user-123", tenant_id="tenant-abc")
    payload = decode_token(token, expected_type="access")
    assert payload["sub"] == "user-123"
    assert payload["tenant_id"] == "tenant-abc"
    assert payload["token_type"] == "access"


def test_refresh_token_roundtrip() -> None:
    token = create_refresh_token(subject="user-123", tenant_id="tenant-abc")
    payload = decode_token(token, expected_type="refresh")
    assert payload["token_type"] == "refresh"


def test_access_token_rejected_when_refresh_expected() -> None:
    """The token_type claim check (app/core/security.py's own DECISION)
    — an otherwise-valid access token must not pass as a refresh token."""
    token = create_access_token(subject="user-123", tenant_id="tenant-abc")
    with pytest.raises(HTTPException) as exc_info:
        decode_token(token, expected_type="refresh")
    assert exc_info.value.status_code == 401


def test_refresh_token_rejected_when_access_expected() -> None:
    token = create_refresh_token(subject="user-123", tenant_id="tenant-abc")
    with pytest.raises(HTTPException) as exc_info:
        decode_token(token, expected_type="access")
    assert exc_info.value.status_code == 401


def test_expired_token_rejected() -> None:
    """Constructs an already-expired token directly (bypassing
    create_access_token's own expiry calculation) to verify decode_token
    actually enforces expiry, not just trusts the caller."""
    settings = get_settings()
    now = datetime.now(UTC)
    expired_payload = {
        "sub": "user-123",
        "tenant_id": "tenant-abc",
        "token_type": "access",
        "iat": now - timedelta(hours=2),
        "exp": now - timedelta(hours=1),
    }
    expired_token = jwt.encode(
        expired_payload, settings.jwt_secret_key, algorithm=settings.jwt_algorithm
    )
    with pytest.raises(HTTPException) as exc_info:
        decode_token(expired_token, expected_type="access")
    assert exc_info.value.status_code == 401


def test_tampered_token_rejected() -> None:
    """A token signed with a different secret must fail signature
    verification — confirms the secret is actually being checked, not
    just the token's structure."""
    now = datetime.now(UTC)
    payload = {
        "sub": "user-123",
        "tenant_id": "tenant-abc",
        "token_type": "access",
        "iat": now,
        "exp": now + timedelta(minutes=60),
    }
    forged_token = jwt.encode(payload, "wrong-secret-entirely", algorithm="HS256")
    with pytest.raises(HTTPException) as exc_info:
        decode_token(forged_token, expected_type="access")
    assert exc_info.value.status_code == 401


def test_access_and_refresh_tokens_are_distinct_strings() -> None:
    """Sanity check that these are genuinely two separate tokens, not
    the same value reused."""
    access = create_access_token(subject="user-123", tenant_id="tenant-abc")
    refresh = create_refresh_token(subject="user-123", tenant_id="tenant-abc")
    assert access != refresh
