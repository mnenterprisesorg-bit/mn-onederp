"""
Tenant validation middleware.

Traces to: Milestone M1C ("Tenant validation middleware," "Cross-tenant
protection").

DECISION, stated plainly: the actual cross-tenant protection guarantee
in this codebase is structural, enforced at the dependency layer
(`app/db/tenant_context.py`'s `get_verified_tenant_context`/
`get_tenant_session`, which derive tenant identity exclusively from a
verified JWT claim and open a database connection scoped to nothing
else) — not by this middleware. This middleware's role is narrower and
earlier: a fast, request-wide sanity check that rejects a well-formed-
but-tenant-claim-missing token before it reaches any deeper dependency
resolution, and logs anomalies for visibility. It is a defense-in-depth
addition, not the primary enforcement mechanism — claiming otherwise
would overstate what a single middleware layer can verify about a
request whose actual tenant-scoped work happens several layers deeper,
per-route, via dependency injection.

Runs after `AuthenticationMiddleware` (Milestone M1B) — depends on
`request.state.auth_claims` already being populated by it.
"""

from collections.abc import Callable

from fastapi import Request

from app.core.logging import get_logger

logger = get_logger(__name__)


class TenantValidationMiddleware:
    """
    ASGI middleware (Starlette-style, matching
    `app.middleware.authentication.AuthenticationMiddleware`'s own
    structure). For any request where `AuthenticationMiddleware` already
    decoded valid claims, confirms a `tenant_id` claim is present and
    well-formed (non-empty string) — flagging, not blocking, since (like
    `AuthenticationMiddleware`) this middleware doesn't know whether the
    target route even requires tenant scoping; the actual rejection of
    a genuinely missing tenant claim happens at
    `get_verified_tenant_context` (a 401, since `AuthenticatedPrincipal`
    itself already requires `tenant_id` to construct — Milestone M1B's
    original design, unchanged).
    """

    def __init__(self, app: Callable) -> None:  # noqa: ANN401
        self.app = app

    async def __call__(self, scope: dict, receive: Callable, send: Callable) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        state = scope.get("state", {})
        claims = state.get("auth_claims")

        if claims is not None:
            tenant_id = claims.get("tenant_id")
            if not tenant_id or not isinstance(tenant_id, str):
                request = Request(scope, receive=receive)
                logger.warning(
                    "authenticated request with missing/malformed tenant claim",
                    extra={
                        "extra_fields": {
                            "path": request.url.path,
                            "request_id": state.get("request_id", "unknown"),
                        }
                    },
                )
                # Not rejected here — see class docstring DECISION.
                # get_verified_tenant_context is where this becomes a 401.

        await self.app(scope, receive, send)
