import asyncio

from fastapi.testclient import TestClient

from app.api.dependencies import get_engagement_service, get_event_broker
from app.api.v1.endpoints.events import event_generator, format_sse, resolve_cursor
from app.application.engagement_service import EngagementService
from app.application.orchestration.fake_runner import FakeEngagementRunner
from app.domain.enums import AgentStatus, EngagementStatus
from app.domain.events import AgentStatusPayload, EventType
from app.infrastructure.events.in_memory import InMemoryEventBroker
from app.infrastructure.repositories.memory import InMemoryEngagementRepository
from app.main import app


def make_service() -> tuple[EngagementService, InMemoryEventBroker]:
    repository = InMemoryEngagementRepository()
    broker = InMemoryEventBroker()
    runner = FakeEngagementRunner(repository, broker, step_delay=0)
    return EngagementService(repository, broker, runner), broker


def test_create_engagement_runs_deterministic_lifecycle_and_snapshot_is_resumable() -> None:
    service, broker = make_service()
    app.dependency_overrides[get_engagement_service] = lambda: service
    app.dependency_overrides[get_event_broker] = lambda: broker

    try:
        with TestClient(app) as client:
            response = client.post(
                "/api/v1/engagements",
                json={"startup_idea": "A scheduling assistant for independent dental clinics."},
            )
            assert response.status_code == 202
            engagement_id = response.json()["id"]

            snapshot = client.get("/api/v1/engagements/{}".format(engagement_id))
            assert snapshot.status_code == 200
            body = snapshot.json()
            assert body["status"] == EngagementStatus.COMPLETED.value
            assert body["completed_sections"] == 7
            assert body["last_event_id"] > 0
            report = client.get(
                "/api/v1/engagements/{}/report.md".format(engagement_id)
            )
            assert report.status_code == 200
            assert report.headers["content-type"].startswith("text/markdown")
            assert "attachment;" in report.headers["content-disposition"]
            assert "## 01. Business thesis" in report.text
    finally:
        app.dependency_overrides.clear()


def test_create_engagement_validates_idea_and_unknown_snapshot_is_404() -> None:
    service, broker = make_service()
    app.dependency_overrides[get_engagement_service] = lambda: service
    app.dependency_overrides[get_event_broker] = lambda: broker

    try:
        with TestClient(app) as client:
            invalid = client.post("/api/v1/engagements", json={"startup_idea": "short"})
            whitespace = client.post(
                "/api/v1/engagements", json={"startup_idea": "            "}
            )
            missing = client.get("/api/v1/engagements/does-not-exist")

            assert invalid.status_code == 422
            assert whitespace.status_code == 422
            assert missing.status_code == 404
    finally:
        app.dependency_overrides.clear()


def test_sse_formatter_emits_id_type_and_typed_json_payload() -> None:
    async def scenario() -> str:
        broker = InMemoryEventBroker()
        event = await broker.publish(
            "eng-test",
            EventType.AGENT_STATUS_CHANGED,
            AgentStatusPayload(
                agent_id="ceo",
                status=AgentStatus.WORKING,
                current_task="Preparing brief",
                confidence=None,
            ),
        )
        return format_sse(event)

    formatted = asyncio.run(scenario())

    assert formatted.startswith("id: 1\nevent: agent.status_changed\ndata: ")
    assert '"agent_id":"ceo"' in formatted
    assert formatted.endswith("\n\n")


def test_sse_cursor_uses_the_newest_query_or_reconnect_header() -> None:
    assert resolve_cursor(after=4, last_event_id=None) == 4
    assert resolve_cursor(after=4, last_event_id="7") == 7


def test_sse_emits_stream_reset_when_snapshot_cursor_cannot_be_replayed() -> None:
    class ConnectedRequest:
        async def is_disconnected(self) -> bool:
            return False

    async def scenario() -> str:
        service, broker = make_service()
        engagement = await service.create(
            "A restart-safe workflow assistant for community clinics."
        )
        snapshot = await service.get(engagement.id)
        assert snapshot is not None
        snapshot.last_event_id = 9
        await service.repository.save(snapshot)
        await broker.seed_cursor(engagement.id, 9)
        stream = event_generator(
            ConnectedRequest(), engagement.id, service, broker, after_id=8
        )
        return await stream.__anext__()

    reset = asyncio.run(scenario())

    assert "event: stream.reset" in reset
    assert '\"latest_event_id\":9' in reset


def test_local_development_origins_can_create_engagements() -> None:
    with TestClient(app) as client:
        response = client.options(
            "/api/v1/engagements",
            headers={
                "Origin": "http://127.0.0.1:3000",
                "Access-Control-Request-Method": "POST",
            },
        )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://127.0.0.1:3000"


def test_cancel_and_retry_actions_expose_terminal_control_contracts() -> None:
    class BlockingRunner:
        async def run(self, engagement_id: str) -> None:
            await asyncio.Event().wait()

    repository = InMemoryEngagementRepository()
    broker = InMemoryEventBroker()
    service = EngagementService(repository, broker, BlockingRunner())
    app.dependency_overrides[get_engagement_service] = lambda: service
    app.dependency_overrides[get_event_broker] = lambda: broker

    try:
        with TestClient(app) as client:
            created = client.post(
                "/api/v1/engagements",
                json={"startup_idea": "A controllable scheduling assistant for clinics."},
            )
            engagement_id = created.json()["id"]

            cancelled = client.post(
                "/api/v1/engagements/{}/actions/cancel".format(engagement_id)
            )
            retried = client.post(
                "/api/v1/engagements/{}/actions/retry".format(engagement_id)
            )

            assert cancelled.status_code == 200
            assert cancelled.json()["status"] == "cancelled"
            assert retried.status_code == 202
            assert retried.json()["status"] == "active"
    finally:
        asyncio.run(service.shutdown())
        app.dependency_overrides.clear()
