"""
Tenant context resolution.

Traces to: Coding Standards Section 9 ("Every database query is
constructed through the shared tenant-context utility... This is the
single most important rule in this document"), Milestone M1C ("Replace
client-supplied tenant header with verified JWT tenant claim wherever
production logic applies").

RESOLVED (Milestone M1C): the header-based placeholder flagged since
Milestone M0 (`X-Tenant-Id`, trivially spoofable) is REMOVED, not just
deprecated. Tenant identity for any authenticated request now comes
exclusively from a verified JWT claim — either the access token's own
`tenant_id` claim (`get_verified_tenant_context`, the standard path for
every authenticated business operation) or the refresh token's claim
(`get_tenant_context_from_refresh_token`, for the login-adjacent flows
that don't yet have an access token).

DECISION: the LOGIN endpoint itself is a genuine exception, not an
oversight — a caller attempting to log in has no token of any kind yet
(that's the entire point of the endpoint). It supplies `tenant_id`
explicitly as part of the login request body, handled directly in
`app/api/auth/router.py`/`AuthenticationService.login` — NOT through
this module's dependencies, and NOT through a header. This is not the
same trust model as a header: an incorrect `tenant_id` at login simply
fails to find the user (the same generic `InvalidCredentialsError` a
wrong password produces) — there is no session or identity yet to leak
across a tenant boundary, so it carries none of the header's risk.

TODO (unchanged from Milestone M0, still out of scope for M1C — "Tenant
Authorization" was not in this milestone's IN SCOPE list): tenant DSN
resolution below still templates a connection string rather than
querying the platform database's `tenant_company` table. The identifier
is now trustworthy (a verified JWT claim); the lookup mechanism it feeds
into is unchanged.
"""

from collections.abc import Generator
from dataclasses import dataclass

from fastapi import Body, Cookie, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.logging import get_logger
from app.core.security import AuthenticatedPrincipal, decode_token, get_current_principal
from app.db.session import build_tenant_session
from app.schemas.auth import LoginRequest

logger = get_logger(__name__)

_REFRESH_COOKIE_NAME = "refresh_token"


@dataclass(frozen=True)
class TenantContext:
    """The resolved identity of 'which tenant this request belongs to' —
    passed alongside the session so a service can log/audit against it
    without re-deriving it."""

    tenant_id: str


def _resolve_tenant_dsn(tenant_id: str) -> str:
    """Resolves a tenant identifier to its database connection string.
    See module TODO — unchanged from Milestone M0, out of scope here."""
    settings = get_settings()
    return settings.tenant_database_dsn_template.format(tenant_id=tenant_id)


def open_session_for_tenant(tenant_id: str) -> Generator[Session, None, None]:
    """
    Shared session-opening logic (Coding Standards Section 1 — no
    duplicated logic), exposed as a public function specifically because
    Milestone M1C's login flow needs it too: login resolves `tenant_id`
    from an explicit request-body field rather than from any dependency
    in this module (see module docstring's DECISION on why that's a
    different, acceptable trust model from the removed header) —
    `app/dependencies/authentication.py`'s login-specific session
    provider calls this directly rather than duplicating the DSN-
    resolution-and-session-construction sequence.
    """
    dsn = _resolve_tenant_dsn(tenant_id)
    session = build_tenant_session(tenant_id, dsn)
    logger.debug("tenant session opened", extra={"extra_fields": {"tenant_id": tenant_id}})
    try:
        yield session
    finally:
        session.close()


# --- Standard path: verified ACCESS token (every authenticated business operation) ---
def get_verified_tenant_context(
    principal: AuthenticatedPrincipal = Depends(get_current_principal),
) -> TenantContext:
    """
    The standard, secure tenant-context dependency. `principal.tenant_id`
    comes from `get_current_principal`, which has already verified the
    access token's signature and expiry (app/core/security.py) — this
    function trusts that verification rather than re-deriving tenant
    identity from anything client-supplied.
    """
    return TenantContext(tenant_id=principal.tenant_id)


def get_tenant_session(
    context: TenantContext = Depends(get_verified_tenant_context),
) -> Generator[Session, None, None]:
    """
    FastAPI dependency yielding a session scoped to the current request's
    tenant, resolved from a verified access token. This is the ONLY
    sanctioned way any authenticated router/service in this codebase
    obtains a tenant-scoped database session (Coding Standards Section
    9) — there is no other code path that constructs one. Every M1A
    dependency provider (`app/dependencies/identity.py`) already depends
    on this function by name; its signature is unchanged, only its
    internal tenant-resolution mechanism is (Milestone M1C).
    """
    yield from open_session_for_tenant(context.tenant_id)


# --- Refresh-token path: for refresh/logout, which have no access token yet ---
def get_tenant_context_from_refresh_token(
    body: dict | None = Body(default=None),
    refresh_token_cookie: str | None = Cookie(default=None, alias=_REFRESH_COOKIE_NAME),
) -> TenantContext:
    """
    Resolves tenant identity from a refresh token's own verified claim —
    used only by `/auth/refresh` and `/auth/logout`, the two operations
    that legitimately hold a refresh token but no access token yet. The
    token is decoded (signature, expiry, and `token_type=refresh` all
    verified — `decode_token` never returns a claim from an unverified
    token) here specifically to extract `tenant_id`; the router's own
    call into `AuthenticationService` decodes it again for the fuller
    revocation check (`UserSessionRepository`) — a small, deliberate
    redundancy in exchange for keeping tenant resolution and business
    validation as separate concerns, not a security gap (decoding is
    fast, deterministic, and idempotent).
    """
    token = (body or {}).get("refresh_token") if body else None
    token = token or refresh_token_cookie
    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="No refresh token provided."
        )
    payload = decode_token(token, expected_type="refresh")
    return TenantContext(tenant_id=payload["tenant_id"])


def get_tenant_session_from_refresh_token(
    context: TenantContext = Depends(get_tenant_context_from_refresh_token),
) -> Generator[Session, None, None]:
    """Same session-opening mechanism as `get_tenant_session`, sourced
    from a refresh token's verified claim instead of an access token's —
    see `get_tenant_context_from_refresh_token`'s own docstring."""
    yield from open_session_for_tenant(context.tenant_id)


# --- Login-specific path: no token exists yet, tenant is an explicit body field ---
def get_tenant_session_for_login(body: LoginRequest) -> Generator[Session, None, None]:
    """
    Login has no access or refresh token yet — tenant identity comes
    from the request body's own `tenant_id` field (see module docstring
    DECISION). Typed as the actual `LoginRequest` schema (imported below
    the other imports, to keep this module's primary imports focused on
    its own db/security concerns) specifically because FastAPI
    de-duplicates an identical Pydantic body-model type declared on both
    a dependency and its route — the body is parsed once, not twice —
    which a generic `dict` typing would not reliably guarantee.
    """
    yield from open_session_for_tenant(body.tenant_id)
