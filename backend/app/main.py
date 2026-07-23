"""
Application bootstrap.

Traces to: Development Blueprint Section 1 (Overall Solution Architecture),
Coding Standards Section 7 (Error Handling — single top-level exception
boundary, never exposing internal detail to any client).

M0/M1A/M1B SCOPE: this file wires up the framework (logging, CORS,
health check, global exception handling, authentication middleware,
versioned API router mount point) and mounts the Authentication router
(Milestone M1B) — the first business-adjacent router this codebase
mounts. No other business module routers are mounted yet.
"""

import uuid
from collections.abc import Awaitable, Callable

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.auth.router import router as auth_router
from app.core.config import get_settings
from app.core.logging import configure_logging, get_logger
from app.middleware.authentication import AuthenticationMiddleware
from app.middleware.tenant_validation import TenantValidationMiddleware

settings = get_settings()
configure_logging()
logger = get_logger(__name__)

app = FastAPI(
    title=settings.app_name,
    version="0.1.0",
    description=(
        "MN OneERP API. Governed by the frozen Enterprise Architecture "
        "Package (Vision through Coding Standards & AI Code Generation "
        "Rules) — see /docs in the repository root, not this OpenAPI /docs."
    ),
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(AuthenticationMiddleware)
app.add_middleware(TenantValidationMiddleware)


@app.middleware("http")
async def add_request_id(request: Request, call_next: Callable[[Request], Awaitable[Response]]) -> Response:
    """
    Tags every request with a correlation ID, present in logs and in the
    response header — the basis for correlating a technical log line back
    to the request that produced it (Coding Standards Section 8).
    """
    request_id = str(uuid.uuid4())
    request.state.request_id = request_id
    response = await call_next(request)
    response.headers["X-Request-Id"] = request_id
    return response


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    """
    The single top-level exception boundary (Coding Standards Section 7,
    Development Blueprint Section 14). Every genuinely unexpected exception
    lands here: logged internally with full detail, returned to the client
    as a generic message with a traceable reference ID — stack traces,
    database errors, and file paths are never exposed to any client,
    regardless of role.
    """
    request_id = getattr(request.state, "request_id", "unknown")
    logger.error(
        "unhandled exception",
        exc_info=exc,
        extra={"extra_fields": {"request_id": request_id, "path": request.url.path}},
    )
    return JSONResponse(
        status_code=500,
        content={
            "error": "internal_error",
            "message": "An unexpected error occurred. Reference this ID when reporting the issue.",
            "reference_id": request_id,
        },
    )


@app.get("/healthz", tags=["framework"])
async def health_check() -> dict[str, str]:
    """
    Framework-level liveness check — not a business operation, not part of
    any module's API Design surface. Used by the deployment environment
    (Docker healthcheck, load balancer) to confirm the process is up.
    """
    return {"status": "ok", "deployment_mode": settings.deployment_mode}


# --- Versioned API mount point -----------------------------------------
app.include_router(auth_router, prefix=settings.api_version_prefix)
# Remaining business module routers attach here the same way, e.g.:
#   from app.module_01_organization.routers import router as org_router
#   app.include_router(org_router, prefix=settings.api_version_prefix)
# None are mounted yet beyond Authentication (Milestone M1B).
