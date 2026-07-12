from typing import Dict, List

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

AGENT_PATHS: List[str] = [
    "business-analyst",
    "market-research",
    "competitor-analysis",
    "product-manager",
    "technical-architect",
    "go-to-market",
    "reviewer",
]


def test_health_check() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
    assert len(response.headers["x-request-id"]) == 32


def test_every_agent_has_a_separate_placeholder_endpoint() -> None:
    for agent_path in AGENT_PATHS:
        response = client.post(
            "/api/v1/agents/{}".format(agent_path),
            json={"startup_idea": "A scheduling assistant for community clinics."},
        )
        assert response.status_code == 200, agent_path
        body: Dict[str, object] = response.json()
        assert body["status"] == "not_implemented", agent_path
        assert body["agent"], agent_path
        assert body["message"], agent_path


def test_agent_input_is_validated() -> None:
    response = client.post(
        "/api/v1/agents/business-analyst",
        json={"startup_idea": ""},
    )
    assert response.status_code == 422
