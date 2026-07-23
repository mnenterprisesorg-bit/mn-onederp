"""
SQLAlchemy declarative bases.

Traces to: Phase 4 Database Architecture Section 1.1 — two schema scopes,
Platform (one shared database) and Tenant (one database per client
company). Two separate declarative bases exist here specifically so a
model can never be ambiguous about which scope it belongs to — a platform-
scope model inheriting from `TenantBase` (or vice versa) is a structural
error a reviewer can catch by inspection, not just a convention to remember.

Framework scaffolding only. No entity models are defined in this file —
see app/platform/ and app/foundation/ for where Cross-Cutting Platform
Foundation models will be added in a subsequent, explicitly-scoped pass.
"""

from sqlalchemy.orm import DeclarativeBase


class PlatformBase(DeclarativeBase):
    """Base for every model that lives in the single shared platform
    database (Phase 4 Section 1: tenant_company, platform_admin_user,
    platform_admin_tenant_access, and the authored — not replicated —
    copies of role/permission/role_permission)."""


class TenantBase(DeclarativeBase):
    """Base for every model that lives inside a tenant's own isolated
    database (Phase 4 Section 1.1: everything else — no tenant_id column
    ever appears on these models, since isolation is at the database-
    instance level, not a row-level filter)."""
