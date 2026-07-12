import asyncio

from app.application.engagement_service import EngagementService
from app.application.task_registry import EngagementTaskRegistry
from app.domain.enums import EngagementStatus
from app.domain.events import EventType
from app.infrastructure.events.in_memory import InMemoryEventBroker
from app.infrastructure.repositories.memory import InMemoryEngagementRepository


class ControlledRunner:
    def __init__(self) -> None:
        self.started = asyncio.Event()
        self.cancelled = asyncio.Event()
        self.release = asyncio.Event()

    async def run(self, engagement_id: str) -> None:
        self.started.set()
        try:
            await self.release.wait()
        except asyncio.CancelledError:
            self.cancelled.set()
            raise


def test_cancel_stops_owned_run_and_persists_terminal_event() -> None:
    async def scenario() -> None:
        repository = InMemoryEngagementRepository()
        broker = InMemoryEventBroker()
        runner = ControlledRunner()
        registry = EngagementTaskRegistry()
        service = EngagementService(repository, broker, runner, registry)
        engagement = await service.create(
            "A controllable workflow assistant for independent clinics."
        )

        assert await service.start(engagement.id) is True
        await runner.started.wait()
        cancelled = await service.cancel(engagement.id)

        assert cancelled.status == EngagementStatus.CANCELLED
        assert cancelled.phase == "Engagement cancelled"
        assert runner.cancelled.is_set()
        events = await broker.list_after(engagement.id, 0)
        assert events[-1].event_type == EventType.ENGAGEMENT_CANCELLED
        assert events[-1].payload.status == EngagementStatus.CANCELLED

    asyncio.run(scenario())


def test_retry_resets_failed_snapshot_and_preserves_monotonic_cursor() -> None:
    async def scenario() -> None:
        repository = InMemoryEngagementRepository()
        broker = InMemoryEventBroker()
        runner = ControlledRunner()
        registry = EngagementTaskRegistry()
        service = EngagementService(repository, broker, runner, registry)
        engagement = await service.create(
            "A retryable workflow assistant for independent clinics."
        )
        failed = await repository.get(engagement.id)
        assert failed is not None
        failed.status = EngagementStatus.FAILED
        failed.phase = "Engagement failed"
        failed.last_event_id = 7
        await repository.save(failed)
        await broker.seed_cursor(engagement.id, 7)

        retried = await service.retry(engagement.id)

        assert retried.status == EngagementStatus.ACTIVE
        assert retried.phase == "Retrying engagement"
        assert retried.last_event_id == 8
        assert retried.messages == []
        assert retried.artifacts == []
        assert await registry.is_running(engagement.id) is True
        runner.release.set()
        await registry.shutdown()

    asyncio.run(scenario())


def test_recover_marks_interrupted_active_work_failed_and_seeds_cursor() -> None:
    async def scenario() -> None:
        repository = InMemoryEngagementRepository()
        broker = InMemoryEventBroker()
        runner = ControlledRunner()
        service = EngagementService(repository, broker, runner)
        engagement = await service.create(
            "A restart-safe workflow assistant for independent clinics."
        )
        interrupted = await repository.get(engagement.id)
        assert interrupted is not None
        interrupted.last_event_id = 12
        await repository.save(interrupted)

        await service.recover()

        recovered = await repository.get(engagement.id)
        assert recovered is not None
        assert recovered.status == EngagementStatus.FAILED
        assert recovered.last_event_id == 13
        events = await broker.list_after(engagement.id, 12)
        assert len(events) == 1
        assert events[0].payload.error == "Engagement interrupted by service restart"

    asyncio.run(scenario())
