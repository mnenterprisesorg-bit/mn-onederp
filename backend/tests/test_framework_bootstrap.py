"""
Framework bootstrap smoke tests.

Traces to: Milestone M0 (Master Implementation Roadmap Section 1) —
"establish the implementation foundation." These tests verify the
scaffolding itself works, not any business rule (there are none yet).
"""

from fastapi.testclient import TestClient


def test_health_check_responds(client: TestClient) -> None:
    response = client.get("/healthz")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["deployment_mode"] in ("saas", "on_premise")


def test_request_id_header_present(client: TestClient) -> None:
    """Every response carries a correlation ID (Coding Standards Section 8)."""
    response = client.get("/healthz")
    assert "X-Request-Id" in response.headers


def test_protected_route_requires_auth() -> None:
    """
    Verifies the authentication dependency actually rejects an
    unauthenticated request — a framework-level guarantee, not a
    business-module test. Uses a throwaway route mounted only for this
    test, since no real protected business route exists yet.
    """
    from fastapi import Depends, FastAPI
    from fastapi.testclient import TestClient as _TestClient

    from app.core.security import get_current_principal

    probe_app = FastAPI()

    @probe_app.get("/probe")
    def probe(principal=Depends(get_current_principal)) -> dict[str, str]:  # noqa: ANN001
        return {"subject": principal.subject}

    probe_client = _TestClient(probe_app)
    response = probe_client.get("/probe")
    assert response.status_code == 403  # HTTPBearer's own auto_error response
