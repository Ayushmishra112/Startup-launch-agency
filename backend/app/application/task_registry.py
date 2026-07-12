import asyncio
import logging
import threading
from contextlib import suppress
from typing import Awaitable, Callable, Dict

logger = logging.getLogger(__name__)


class EngagementTaskRegistry:
    def __init__(self) -> None:
        self._tasks: Dict[str, asyncio.Task] = {}
        self._lock = threading.Lock()

    async def start(
        self,
        engagement_id: str,
        work: Callable[[], Awaitable[None]],
    ) -> bool:
        with self._lock:
            existing = self._tasks.get(engagement_id)
            if existing is not None and not existing.done():
                return False
            task = asyncio.create_task(self._run(engagement_id, work))
            self._tasks[engagement_id] = task
            return True

    async def cancel(self, engagement_id: str) -> bool:
        with self._lock:
            task = self._tasks.get(engagement_id)
            if task is None or task.done():
                return False
            task.cancel()
        with suppress(asyncio.CancelledError):
            await task
        return True

    async def is_running(self, engagement_id: str) -> bool:
        with self._lock:
            task = self._tasks.get(engagement_id)
            return task is not None and not task.done()

    async def shutdown(self) -> None:
        with self._lock:
            tasks = [task for task in self._tasks.values() if not task.done()]
            for task in tasks:
                task.cancel()
        if tasks:
            await asyncio.gather(*tasks, return_exceptions=True)

    async def _run(
        self,
        engagement_id: str,
        work: Callable[[], Awaitable[None]],
    ) -> None:
        try:
            await work()
        except asyncio.CancelledError:
            raise
        except Exception:
            logger.exception(
                "Engagement task escaped its service boundary",
                extra={"engagement_id": engagement_id},
            )
        finally:
            current = asyncio.current_task()
            with self._lock:
                if self._tasks.get(engagement_id) is current:
                    self._tasks.pop(engagement_id, None)
