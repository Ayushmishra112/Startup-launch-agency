import asyncio

import pytest
from pydantic import ValidationError

from app.domain.enums import AgentStatus
from app.domain.events import AgencyEvent, AgentStatusPayload, EventType
from app.infrastructure.events.in_memory import InMemoryEventBroker


def test_broker_assigns_monotonic_ids_and_replays_after_cursor() -> None:
    async def scenario() -> None:
        broker = InMemoryEventBroker()
        payload = AgentStatusPayload(
            agent_id="ceo",
            status=AgentStatus.WORKING,
            current_task="Preparing brief",
            confidence=None,
        )

        first = await broker.publish("eng-1", EventType.AGENT_STATUS_CHANGED, payload)
        second = await broker.publish("eng-1", EventType.AGENT_STATUS_CHANGED, payload)
        other = await broker.publish("eng-2", EventType.AGENT_STATUS_CHANGED, payload)

        assert first.event_id == 1
        assert second.event_id == 2
        assert other.event_id == 1
        assert await broker.list_after("eng-1", 1) == [second]

    asyncio.run(scenario())


def test_wait_for_events_wakes_when_event_is_published() -> None:
    async def scenario() -> None:
        broker = InMemoryEventBroker()
        payload = AgentStatusPayload(
            agent_id="business-analyst",
            status=AgentStatus.WORKING,
            current_task="Framing the problem",
            confidence=None,
        )

        waiter = asyncio.create_task(broker.wait_for_events("eng-1", after_id=0, timeout=1.0))
        await asyncio.sleep(0)
        published = await broker.publish("eng-1", EventType.AGENT_STATUS_CHANGED, payload)

        assert await waiter == [published]

    asyncio.run(scenario())


def test_wait_for_events_returns_empty_on_timeout() -> None:
    async def scenario() -> None:
        broker = InMemoryEventBroker()
        events = await broker.wait_for_events("eng-1", after_id=0, timeout=0.01)
        assert events == []

    asyncio.run(scenario())


def test_broker_seeds_monotonic_cursor_after_restart() -> None:
    async def scenario() -> None:
        broker = InMemoryEventBroker()
        await broker.seed_cursor("eng-restarted", 42)
        await broker.seed_cursor("eng-restarted", 12)

        event = await broker.publish(
            "eng-restarted",
            EventType.AGENT_STATUS_CHANGED,
            AgentStatusPayload(
                agent_id="ceo",
                status=AgentStatus.WORKING,
                current_task="Recovered work",
                confidence=None,
            ),
        )

        assert event.event_id == 43
        assert await broker.list_after("eng-restarted", 0) == [event]

    asyncio.run(scenario())


def test_event_type_rejects_a_mismatched_payload_model() -> None:
    with pytest.raises(ValidationError, match="payload does not match event type"):
        AgencyEvent.model_validate(
            {
                "event_id": 1,
                "engagement_id": "eng-test",
                "event_type": EventType.MESSAGE_CREATED,
                "timestamp": "2026-07-12T10:00:00Z",
                "payload": {
                    "agent_id": "ceo",
                    "status": AgentStatus.WORKING,
                    "current_task": "Preparing brief",
                    "confidence": None,
                },
            }
        )

    with pytest.raises(ValidationError, match="payload does not match event type"):
        AgencyEvent.model_validate(
            {
                "event_id": 2,
                "engagement_id": "eng-test",
                "event_type": EventType.ENGAGEMENT_COMPLETED,
                "timestamp": "2026-07-12T10:00:00Z",
                "payload": {
                    "status": "failed",
                    "phase": "Engagement failed",
                    "client": "Project Test",
                    "error": "Agency execution failed",
                },
            }
        )
