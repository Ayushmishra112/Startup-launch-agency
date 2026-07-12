import threading
from typing import Dict, List, Optional

from app.domain.engagement import EngagementSnapshot


class InMemoryEngagementRepository:
    def __init__(self) -> None:
        self._engagements: Dict[str, EngagementSnapshot] = {}
        self._lock = threading.Lock()

    async def add(self, engagement: EngagementSnapshot) -> None:
        with self._lock:
            if engagement.id in self._engagements:
                raise ValueError("Engagement already exists")
            self._engagements[engagement.id] = engagement.model_copy(deep=True)

    async def get(self, engagement_id: str) -> Optional[EngagementSnapshot]:
        with self._lock:
            engagement = self._engagements.get(engagement_id)
            return engagement.model_copy(deep=True) if engagement else None

    async def save(self, engagement: EngagementSnapshot) -> None:
        with self._lock:
            if engagement.id not in self._engagements:
                raise KeyError(engagement.id)
            self._engagements[engagement.id] = engagement.model_copy(deep=True)

    async def list(self) -> List[EngagementSnapshot]:
        with self._lock:
            return [
                engagement.model_copy(deep=True)
                for engagement in sorted(
                    self._engagements.values(),
                    key=lambda item: (item.created_at, item.id),
                )
            ]
