import asyncio

from app.application.task_registry import EngagementTaskRegistry


def test_task_registry_prevents_duplicate_runs_and_cancels_owned_task() -> None:
    async def scenario() -> None:
        registry = EngagementTaskRegistry()
        started = asyncio.Event()
        cancelled = asyncio.Event()

        async def work() -> None:
            started.set()
            try:
                await asyncio.Event().wait()
            except asyncio.CancelledError:
                cancelled.set()
                raise

        assert await registry.start("eng-task", work) is True
        await started.wait()
        assert await registry.start("eng-task", work) is False
        assert await registry.is_running("eng-task") is True

        assert await registry.cancel("eng-task") is True

        assert cancelled.is_set()
        assert await registry.is_running("eng-task") is False

    asyncio.run(scenario())


def test_task_registry_removes_completed_tasks() -> None:
    async def scenario() -> None:
        registry = EngagementTaskRegistry()
        completed = asyncio.Event()

        async def work() -> None:
            completed.set()

        assert await registry.start("eng-complete", work) is True
        await completed.wait()
        await asyncio.sleep(0)

        assert await registry.is_running("eng-complete") is False

    asyncio.run(scenario())
