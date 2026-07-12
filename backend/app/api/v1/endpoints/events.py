from typing import AsyncIterator, Optional

from fastapi import APIRouter, Depends, Header, HTTPException, Request
from fastapi.responses import StreamingResponse

from app.api.dependencies import get_engagement_service, get_event_broker
from app.application.engagement_service import EngagementService
from app.core.config import settings
from app.domain.events import AgencyEvent, EventType, StreamResetPayload
from app.infrastructure.events.in_memory import InMemoryEventBroker

router = APIRouter(prefix="/engagements", tags=["engagement-events"])


def format_sse(event: AgencyEvent) -> str:
    return "id: {}\nevent: {}\ndata: {}\n\n".format(
        event.event_id, event.event_type.value, event.model_dump_json()
    )


def resolve_cursor(after: int, last_event_id: Optional[str]) -> int:
    reconnect_cursor = int(last_event_id or "0")
    return max(after, reconnect_cursor)


async def event_generator(
    request: Request,
    engagement_id: str,
    service: EngagementService,
    broker: InMemoryEventBroker,
    after_id: int,
) -> AsyncIterator[str]:
    cursor = after_id
    while not await request.is_disconnected():
        replay = await broker.list_after(engagement_id, cursor)
        if replay:
            for event in replay:
                cursor = event.event_id
                yield format_sse(event)
            continue
        snapshot = await service.get(engagement_id)
        if snapshot is not None and cursor != snapshot.last_event_id:
            yield format_sse(
                AgencyEvent.create(
                    event_id=snapshot.last_event_id,
                    engagement_id=engagement_id,
                    event_type=EventType.STREAM_RESET,
                    payload=StreamResetPayload(
                        latest_event_id=snapshot.last_event_id
                    ),
                )
            )
            return
        events = await broker.wait_for_events(
            engagement_id, cursor, timeout=settings.sse_heartbeat_seconds
        )
        if not events:
            snapshot = await service.get(engagement_id)
            if snapshot is not None and cursor != snapshot.last_event_id:
                yield format_sse(
                    AgencyEvent.create(
                        event_id=snapshot.last_event_id,
                        engagement_id=engagement_id,
                        event_type=EventType.STREAM_RESET,
                        payload=StreamResetPayload(
                            latest_event_id=snapshot.last_event_id
                        ),
                    )
                )
                return
            yield ": heartbeat\n\n"
            continue
        for event in events:
            cursor = event.event_id
            yield format_sse(event)


@router.get("/{engagement_id}/events")
async def stream_engagement_events(
    engagement_id: str,
    request: Request,
    after: int = 0,
    last_event_id: Optional[str] = Header(default=None, alias="Last-Event-ID"),
    service: EngagementService = Depends(get_engagement_service),
    broker: InMemoryEventBroker = Depends(get_event_broker),
) -> StreamingResponse:
    if await service.get(engagement_id) is None:
        raise HTTPException(status_code=404, detail="Engagement not found")
    try:
        cursor = resolve_cursor(after, last_event_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid Last-Event-ID")
    return StreamingResponse(
        event_generator(request, engagement_id, service, broker, cursor),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
