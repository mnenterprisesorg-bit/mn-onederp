"""
Identity Foundation — dependency injection registration.

Traces to: Coding Standards Section 13 (Dependency Injection Rules).
First real use of `app/dependencies/` (reserved, empty, at the
repository-hardening pass specifically for "module-specific dependencies
... a different, narrower thing than the framework-level ones already
built" — this is exactly that).

Every provider function below is a FastAPI dependency: it declares what
it needs via `Depends(...)`, constructs exactly one object, and returns
it. No provider function here reaches for global state or constructs its
own session — the tenant-scoped session comes from
`app/db/tenant_context.py` (Milestone M0), unchanged and un-bypassed.

OUT OF SCOPE for this milestone: no router depends on these yet — no
API layer exists for Identity Foundation (Login/Current-User endpoints
are explicitly excluded). These providers exist so the next milestone
that DOES add routers has them ready, and so the strict layering rule
(API → Service → Repository → Database) has something concrete to depend
on when that time comes.
"""

from fastapi import Depends
from sqlalchemy.orm import Session

from app.db.tenant_context import get_tenant_session
from app.repositories.app_user import AppUserRepository
from app.repositories.permission import PermissionRepository
from app.repositories.role import RoleRepository
from app.repositories.role_permission import RolePermissionRepository
from app.repositories.user_role import UserRoleRepository
from app.services.app_user import AppUserService
from app.services.permission import PermissionService
from app.services.role import RoleService
from app.services.role_permission import RolePermissionService
from app.services.user_role import UserRoleService


# --- Repository providers -------------------------------------------
def get_app_user_repository(session: Session = Depends(get_tenant_session)) -> AppUserRepository:
    return AppUserRepository(session)


def get_role_repository(session: Session = Depends(get_tenant_session)) -> RoleRepository:
    return RoleRepository(session)


def get_permission_repository(session: Session = Depends(get_tenant_session)) -> PermissionRepository:
    return PermissionRepository(session)


def get_role_permission_repository(
    session: Session = Depends(get_tenant_session),
) -> RolePermissionRepository:
    return RolePermissionRepository(session)


def get_user_role_repository(session: Session = Depends(get_tenant_session)) -> UserRoleRepository:
    return UserRoleRepository(session)


# --- Service providers -------------------------------------------
def get_app_user_service(
    repository: AppUserRepository = Depends(get_app_user_repository),
) -> AppUserService:
    return AppUserService(repository)


def get_role_service(repository: RoleRepository = Depends(get_role_repository)) -> RoleService:
    return RoleService(repository)


def get_permission_service(
    repository: PermissionRepository = Depends(get_permission_repository),
) -> PermissionService:
    return PermissionService(repository)


def get_role_permission_service(
    repository: RolePermissionRepository = Depends(get_role_permission_repository),
) -> RolePermissionService:
    return RolePermissionService(repository)


def get_user_role_service(
    repository: UserRoleRepository = Depends(get_user_role_repository),
) -> UserRoleService:
    return UserRoleService(repository)
