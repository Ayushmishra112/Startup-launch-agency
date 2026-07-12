import asyncio
import logging
from datetime import datetime, timezone
from typing import Optional
from uuid import uuid4

from app.domain.engagement import EngagementSnapshot
from app.domain.enums import AgentStatus, EngagementStatus
from app.domain.events import (
    EngagementFailedPayload,
    EngagementUpdatedPayload,
    EventType,
)
from app.domain.ports import EngagementRepository, EngagementRunner, EventBroker
from app.application.task_registry import EngagementTaskRegistry

logger = logging.getLogger(__name__)


class EngagementService:
    def __init__(
        self,
        repository: EngagementRepository,
        broker: EventBroker,
        runner: EngagementRunner,
        task_registry: Optional[EngagementTaskRegistry] = None,
    ) -> None:
        self.repository = repository
        self.broker = broker
        self.runner = runner
        self.task_registry = task_registry or EngagementTaskRegistry()

    async def create(self, idea: str) -> EngagementSnapshot:
        engagement = EngagementSnapshot.create(
            engagement_id="eng-{}".format(uuid4().hex[:12]),
            idea=idea,
        )
        await self.repository.add(engagement)
        return engagement

    async def get(self, engagement_id: str) -> Optional[EngagementSnapshot]:
        return await self.repository.get(engagement_id)

    async def start(self, engagement_id: str) -> bool:
        engagement = await self.repository.get(engagement_id)
        if engagement is None:
            raise KeyError(engagement_id)
        if engagement.status != EngagementStatus.ACTIVE:
            raise ValueError("Only active engagements can be started")
        return await self.task_registry.start(
            engagement_id,
            lambda: self.run(engagement_id),
        )

    async def run(self, engagement_id: str) -> None:
        try:
            await self.runner.run(engagement_id)
        except asyncio.CancelledError:
            raise
        except Exception:
            logger.exception(
                "Engagement runner failed",
                extra={"engagement_id": engagement_id},
            )
            await self._mark_failed(engagement_id)

    async def cancel(self, engagement_id: str) -> EngagementSnapshot:
        engagement = await self.repository.get(engagement_id)
        if engagement is None:
            raise KeyError(engagement_id)
        if engagement.status != EngagementStatus.ACTIVE:
            raise ValueError("Only active engagements can be cancelled")

        await self.task_registry.cancel(engagement_id)
        latest = await self.repository.get(engagement_id)
        if latest is None:
            raise KeyError(engagement_id)
        if latest.status != EngagementStatus.ACTIVE:
            return latest

        latest.status = EngagementStatus.CANCELLED
        latest.phase = "Engagement cancelled"
        for agent in latest.agents.values():
            if agent.status == AgentStatus.WORKING:
                agent.status = AgentStatus.ERROR
                agent.current_task = "Cancelled by user"
        latest.updated_at = datetime.now(timezone.utc)
        await self.repository.save(latest)
        event = await self.broker.publish(
            engagement_id,
            EventType.ENGAGEMENT_CANCELLED,
            EngagementUpdatedPayload(
                status=latest.status,
                phase=latest.phase,
                client=latest.client,
            ),
        )
        latest.last_event_id = event.event_id
        latest.updated_at = event.timestamp
        await self.repository.save(latest)
        return latest

    async def retry(self, engagement_id: str) -> EngagementSnapshot:
        previous = await self.repository.get(engagement_id)
        if previous is None:
            raise KeyError(engagement_id)
        if previous.status not in {
            EngagementStatus.FAILED,
            EngagementStatus.CANCELLED,
        }:
            raise ValueError("Only failed or cancelled engagements can be retried")
        if await self.task_registry.is_running(engagement_id):
            raise ValueError("Engagement is already running")

        await self.broker.seed_cursor(engagement_id, previous.last_event_id)
        retried = EngagementSnapshot.create(engagement_id, previous.idea)
        retried.created_at = previous.created_at
        retried.phase = "Retrying engagement"
        retried.last_event_id = previous.last_event_id
        await self.repository.save(retried)
        event = await self.broker.publish(
            engagement_id,
            EventType.ENGAGEMENT_UPDATED,
            EngagementUpdatedPayload(
                status=retried.status,
                phase=retried.phase,
                client=retried.client,
            ),
        )
        retried.last_event_id = event.event_id
        retried.updated_at = event.timestamp
        await self.repository.save(retried)
        await self.start(engagement_id)
        return retried

    async def recover(self) -> None:
        for engagement in await self.repository.list():
            await self.broker.seed_cursor(
                engagement.id, engagement.last_event_id
            )
            if engagement.status == EngagementStatus.ACTIVE:
                await self._mark_failed(
                    engagement.id,
                    error="Engagement interrupted by service restart",
                )

    async def shutdown(self) -> None:
        await self.task_registry.shutdown()

    async def _mark_failed(
        self,
        engagement_id: str,
        error: str = "Agency execution failed",
    ) -> None:
        engagement = await self.repository.get(engagement_id)
        if engagement is None:
            return

        engagement.status = EngagementStatus.FAILED
        engagement.phase = "Engagement failed"
        for agent in engagement.agents.values():
            if agent.status == AgentStatus.WORKING:
                agent.status = AgentStatus.ERROR
                agent.current_task = "Execution interrupted"

        engagement.updated_at = datetime.now(timezone.utc)
        await self.repository.save(engagement)

        try:
            event = await self.broker.publish(
                engagement_id,
                EventType.ENGAGEMENT_FAILED,
                EngagementFailedPayload(
                    status=engagement.status,
                    phase=engagement.phase,
                    client=engagement.client,
                    error=error,
                ),
            )
        except Exception:
            logger.exception(
                "Failed to publish terminal engagement event",
                extra={"engagement_id": engagement_id},
            )
            return

        engagement.last_event_id = event.event_id
        engagement.updated_at = event.timestamp
        await self.repository.save(engagement)
