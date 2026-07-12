import asyncio

from app.application.engagement_service import EngagementService
from app.application.orchestration.fake_runner import FakeEngagementRunner
from app.domain.engagement import EngagementSnapshot
from app.domain.enums import AgentStatus, EngagementStatus, ReportSectionStatus
from app.domain.events import EngagementFailedPayload, EventType
from app.infrastructure.events.in_memory import InMemoryEventBroker
from app.infrastructure.repositories.memory import InMemoryEngagementRepository


def test_fake_runner_advances_the_whole_agency_and_completes_report() -> None:
    async def scenario() -> None:
        repository = InMemoryEngagementRepository()
        broker = InMemoryEventBroker()
        engagement = EngagementSnapshot.create(
            engagement_id="eng-test",
            idea="A workflow assistant that helps independent clinics reduce missed appointments.",
        )
        await repository.add(engagement)

        runner = FakeEngagementRunner(repository, broker, step_delay=0)
        await runner.run("eng-test")

        completed = await repository.get("eng-test")
        assert completed is not None
        assert completed.status == EngagementStatus.COMPLETED
        assert completed.phase == "Recommendation ready"
        assert completed.completed_sections == 7
        assert all(agent.status == AgentStatus.COMPLETED for agent in completed.agents.values())
        assert all(section.status == ReportSectionStatus.READY for section in completed.report_sections)
        assert len(completed.messages) >= 8

        events = await broker.list_after("eng-test", 0)
        assert events[0].event_type == EventType.ENGAGEMENT_UPDATED
        assert events[-1].event_type == EventType.ENGAGEMENT_COMPLETED
        assert completed.last_event_id == events[-1].event_id
        assert {event.event_type for event in events} >= {
            EventType.AGENT_STATUS_CHANGED,
            EventType.MESSAGE_CREATED,
            EventType.REPORT_SECTION_UPDATED,
        }

    asyncio.run(scenario())


def test_fake_runner_preserves_the_users_idea_in_the_engagement() -> None:
    async def scenario() -> None:
        repository = InMemoryEngagementRepository()
        broker = InMemoryEventBroker()
        idea = "A platform that coordinates reusable packaging between restaurants and customers."
        await repository.add(EngagementSnapshot.create("eng-test", idea))

        await FakeEngagementRunner(repository, broker, step_delay=0).run("eng-test")

        completed = await repository.get("eng-test")
        assert completed is not None
        assert completed.idea == idea
        assert idea in completed.messages[0].message

    asyncio.run(scenario())


def test_engagement_service_marks_snapshot_failed_when_runner_crashes() -> None:
    class FailingRunner:
        async def run(self, engagement_id: str) -> None:
            raise RuntimeError("provider unavailable")

    async def scenario() -> None:
        repository = InMemoryEngagementRepository()
        broker = InMemoryEventBroker()
        service = EngagementService(repository, broker, FailingRunner())
        engagement = await service.create(
            "A workflow assistant for independent clinics with recurring scheduling problems."
        )

        await service.run(engagement.id)

        failed = await repository.get(engagement.id)
        assert failed is not None
        assert failed.status == EngagementStatus.FAILED
        assert failed.phase == "Engagement failed"
        events = await broker.list_after(engagement.id, 0)
        assert events[-1].event_type == EventType.ENGAGEMENT_FAILED
        assert isinstance(events[-1].payload, EngagementFailedPayload)
        assert events[-1].payload.error == "Agency execution failed"
        assert failed.last_event_id == events[-1].event_id

    asyncio.run(scenario())


def test_runner_failure_is_persisted_even_when_failure_event_publish_breaks() -> None:
    class FailingRunner:
        async def run(self, engagement_id: str) -> None:
            raise RuntimeError("runner failed")

    class FailingBroker(InMemoryEventBroker):
        async def publish(self, engagement_id, event_type, payload):
            raise RuntimeError("broker failed")

    async def scenario() -> None:
        repository = InMemoryEngagementRepository()
        broker = FailingBroker()
        service = EngagementService(repository, broker, FailingRunner())
        engagement = await service.create(
            "A workflow assistant for independent clinics with recurring scheduling problems."
        )

        await service.run(engagement.id)

        failed = await repository.get(engagement.id)
        assert failed is not None
        assert failed.status == EngagementStatus.FAILED
        assert failed.phase == "Engagement failed"

    asyncio.run(scenario())
