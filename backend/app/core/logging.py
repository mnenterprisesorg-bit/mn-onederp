"""
Technical/operational logging setup.

Traces to: Coding Standards Section 8 (Logging Standards), Development
Blueprint Section 13 (Logging & Audit Strategy).

CRITICAL DISTINCTION (Coding Standards Section 8, Blueprint Section 13):
this module configures TECHNICAL logging (errors, performance, request
tracing) — it is NOT the business audit trail. The business audit trail is
Phase 4's Tier 1/2/3 audit columns and Tier 3 history tables, populated by
each module's own service layer, not by this logger. Never conflate the two.

Framework scaffolding only. No business logic lives here.
"""

import logging
import sys
from typing import Any

from app.core.config import get_settings

# Fields that must never appear in a log line, regardless of level —
# Coding Standards Section 8: "Never logged, at any level, under any
# circumstance." This is a starting list; every module that logs request/
# response payloads must extend it for its own sensitive fields.
_NEVER_LOG_FIELDS = frozenset(
    {
        "password",
        "jwt_secret_key",
        "encrypted_credentials_ref",
        "auth_token_hash",
        "token_hash",
    }
)


class RedactingFilter(logging.Filter):
    """
    Strips known-sensitive field names from structured log records before
    they're emitted. This is a safety net, not a substitute for callers
    being careful about what they pass to the logger.
    """

    def filter(self, record: logging.LogRecord) -> bool:
        extra: dict[str, Any] | None = getattr(record, "extra_fields", None)
        if extra:
            for key in list(extra.keys()):
                if key.lower() in _NEVER_LOG_FIELDS:
                    extra[key] = "[REDACTED]"
        return True


def configure_logging() -> None:
    """
    Configures the root logger once, at application startup. Structured,
    queryable, correlated to a request/tenant/actor where available
    (Coding Standards Section 8) — the exact structured-output format
    (JSON vs. key=value) is a Phase 8 implementation choice left open here;
    this skeleton establishes the level, filter, and handler wiring only.
    """
    settings = get_settings()

    handler = logging.StreamHandler(sys.stdout)
    handler.addFilter(RedactingFilter())
    handler.setFormatter(
        logging.Formatter(
            fmt="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
            datefmt="%Y-%m-%dT%H:%M:%S%z",
        )
    )

    root_logger = logging.getLogger()
    root_logger.setLevel(settings.log_level)
    root_logger.handlers = [handler]


def get_logger(name: str) -> logging.Logger:
    """Standard logger accessor — every module logs through this, never
    through a module-level `print()` or an ad hoc logger instance."""
    return logging.getLogger(name)
