"""
Shared pytest fixtures.

Traces to: Coding Standards Section 15 (Testing Strategy), Master
Implementation Roadmap Section 7 (per-milestone gate: unit + integration
tests must pass before merge).
"""

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client() -> TestClient:
    """A TestClient against the app — no real database or network
    dependency for framework-level tests like the health check."""
    return TestClient(app)
