"""
Application configuration.

Traces to: Development Blueprint Section 15 (Configuration & Environment
Management). Deployment-mode-specific behavior (SaaS vs. On-Premise) is
entirely configuration-driven — this module is what makes that possible.
The same compiled application reads different values from the environment;
it never branches on deployment mode in code (Blueprint Section 15, BRS
Section 5.1's "without changing application code" requirement).

Framework scaffolding only. No business logic lives here.
"""

from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    Single source of runtime configuration, loaded from environment
    variables (or a .env file in local development — see .env.example).

    DECISION: secrets (DB credentials, JWT signing key, payment provider
    credentials) are read from environment variables here, which in a real
    deployment are themselves populated from a secrets-management mechanism
    (Phase 4's `encrypted_credentials_ref` pattern, Coding Standards Section
    9). This module never hardcodes or logs a secret value.
    """

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # --- Deployment mode (BRS Section 5.1 dual-deployment requirement) ---
    deployment_mode: Literal["saas", "on_premise"] = "saas"
    environment: Literal["local", "development", "staging", "production"] = "local"

    # --- Application identity ---
    app_name: str = "MN OneERP API"
    api_version_prefix: str = "/api/v1"  # Development Blueprint Section 10: URL-path versioning

    # --- Database (platform + per-tenant, Phase 4 Section 1.1) ---
    platform_database_url: str = Field(
        default="postgresql+psycopg://postgres:postgres@localhost:5432/mn_onederp_platform"
    )
    # DECISION: per-tenant DB connection resolution (which tenant DB a request
    # is scoped to) is NOT a static setting — it's resolved per-request by the
    # tenant-context framework (see app/db/tenant_context.py). This setting is
    # only the connection template used to build a tenant's DSN.
    tenant_database_dsn_template: str = Field(
        default="postgresql+psycopg://postgres:postgres@localhost:5432/mn_onederp_tenant_{tenant_id}"
    )

    # --- Auth (Coding Standards Section 9, Development Blueprint Section 9) ---
    jwt_secret_key: str = Field(default="CHANGE_ME_IN_ENV_NEVER_COMMIT")
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    refresh_token_expire_days: int = 30

    # --- Password policy & failed-login lockout (CR-008, SEC-002) ---
    password_min_length: int = 10
    password_require_uppercase: bool = True
    password_require_lowercase: bool = True
    password_require_digit: bool = True
    password_require_special_char: bool = True
    failed_login_lockout_threshold: int = 5
    failed_login_lockout_duration_minutes: int = 15
    offline_session_max_days: int = 7  # Engineer App offline auth ceiling, SRS Module 11

    # --- File & Media Storage (Blueprint Section 12) ---
    storage_backend: Literal["cloud_object_storage", "local_filesystem"] = "local_filesystem"
    storage_local_path: str = "./var/storage"

    # --- Logging (Blueprint Section 13) ---
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"

    # --- CORS (framework-level, not a business concern) ---
    cors_allowed_origins: list[str] = Field(default_factory=lambda: ["http://localhost:3000"])


@lru_cache
def get_settings() -> Settings:
    """Cached settings singleton — read once per process, not per request."""
    return Settings()
