"""
Dependency injection foundation.

Traces to: Coding Standards Section 13 (Dependency Injection Rules —
"services receive their dependencies via constructor or parameter
injection, never self-instantiated internally, never reached from
global/module-level mutable state").

This module is a single, discoverable place that re-exports the framework-
level dependencies every router/service depends on. It defines no new
dependency of its own — its only job is to be the one obvious place a
contributor building Module 1's routers (or any later module) looks first,
per Coding Standards Section 14 (module isolation: shared framework
plumbing lives in one place, never reimplemented per module).
"""

from app.core.security import AuthenticatedPrincipal, get_current_principal
from app.db.session import get_platform_session
from app.db.tenant_context import TenantContext, get_tenant_context, get_tenant_session

__all__ = [
    "AuthenticatedPrincipal",
    "get_current_principal",
    "get_platform_session",
    "TenantContext",
    "get_tenant_context",
    "get_tenant_session",
]
