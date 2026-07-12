import asyncio
from collections import defaultdict
from typing import DefaultDict, Dict, List

from app.domain.events import AgencyEvent, EventPayload, EventType


class InMemoryEventBroker:
    def __init__(self) -> None:
        self._events: DefaultDict[str, List[AgencyEvent]] = defaultdict(list)
        self._cursors: DefaultDict[str, int] = defaultdict(int)
        self._conditions: Dict[str, asyncio.Condition] = {}

    def _condition(self, engagement_id: str) -> asyncio.Condition:
        if engagement_id not in self._conditions:
            self._conditions[engagement_id] = asyncio.Condition()
        return self._conditions[engagement_id]

    async def publish(
        self, engagement_id: str, event_type: EventType, payload: EventPayload
    ) -> AgencyEvent:
        condition = self._condition(engagement_id)
        async with condition:
            self._cursors[engagement_id] += 1
            event = AgencyEvent.create(
                event_id=self._cursors[engagement_id],
                engagement_id=engagement_id,
                event_type=event_type,
                payload=payload,
            )
            self._events[engagement_id].append(event)
            condition.notify_all()
            return event.model_copy(deep=True)

    async def seed_cursor(self, engagement_id: str, cursor: int) -> None:
        condition = self._condition(engagement_id)
        async with condition:
            self._cursors[engagement_id] = max(
                self._cursors[engagement_id], cursor
            )

    async def list_after(self, engagement_id: str, after_id: int) -> List[AgencyEvent]:
        condition = self._condition(engagement_id)
        async with condition:
            return [
                event.model_copy(deep=True)
                for event in self._events[engagement_id]
                if event.event_id > after_id
            ]

    async def wait_for_events(
        self, engagement_id: str, after_id: int, timeout: float
    ) -> List[AgencyEvent]:
        condition = self._condition(engagement_id)
        async with condition:
            existing = [event for event in self._events[engagement_id] if event.event_id > after_id]
            if not existing:
                try:
                    await asyncio.wait_for(condition.wait(), timeout=timeout)
                except asyncio.TimeoutError:
                    return []
            return [
                event.model_copy(deep=True)
                for event in self._events[engagement_id]
                if event.event_id > after_id
            ]
