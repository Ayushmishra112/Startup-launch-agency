from typing import List, Optional, Protocol

from app.domain.engagement import EngagementSnapshot
from app.domain.events import AgencyEvent, EventPayload, EventType


class EngagementRepository(Protocol):
    async def add(self, engagement: EngagementSnapshot) -> None:
        ...

    async def get(self, engagement_id: str) -> Optional[EngagementSnapshot]:
        ...

    async def save(self, engagement: EngagementSnapshot) -> None:
        ...

    async def list(self) -> List[EngagementSnapshot]:
        ...


class EventBroker(Protocol):
    async def seed_cursor(self, engagement_id: str, cursor: int) -> None:
        ...

    async def publish(
        self, engagement_id: str, event_type: EventType, payload: EventPayload
    ) -> AgencyEvent:
        ...

    async def list_after(self, engagement_id: str, after_id: int) -> List[AgencyEvent]:
        ...

    async def wait_for_events(
        self, engagement_id: str, after_id: int, timeout: float
    ) -> List[AgencyEvent]:
        ...


class EngagementRunner(Protocol):
    async def run(self, engagement_id: str) -> None:
        ...
