from datetime import datetime, timezone
from enum import Enum
from typing import Literal, Optional, Union

from pydantic import BaseModel, model_validator

from app.domain.engagement import DiscussionMessage, ReportSectionState
from app.domain.enums import AgentStatus, EngagementStatus


class EventType(str, Enum):
    ENGAGEMENT_UPDATED = "engagement.updated"
    AGENT_STATUS_CHANGED = "agent.status_changed"
    MESSAGE_CREATED = "agent.message_created"
    REPORT_SECTION_UPDATED = "report.section_updated"
    ENGAGEMENT_COMPLETED = "engagement.completed"
    ENGAGEMENT_FAILED = "engagement.failed"
    ENGAGEMENT_CANCELLED = "engagement.cancelled"
    STREAM_RESET = "stream.reset"


class AgentStatusPayload(BaseModel):
    agent_id: str
    status: AgentStatus
    current_task: str
    confidence: Optional[int] = None


class MessageCreatedPayload(BaseModel):
    message: DiscussionMessage


class ReportSectionPayload(BaseModel):
    section: ReportSectionState
    completed_sections: int


class EngagementUpdatedPayload(BaseModel):
    status: EngagementStatus
    phase: str
    client: str


class EngagementFailedPayload(EngagementUpdatedPayload):
    error: str


class StreamResetPayload(BaseModel):
    latest_event_id: int
    reason: Literal["replay_unavailable"] = "replay_unavailable"


EventPayload = Union[
    AgentStatusPayload,
    MessageCreatedPayload,
    ReportSectionPayload,
    EngagementFailedPayload,
    EngagementUpdatedPayload,
    StreamResetPayload,
]


class AgencyEvent(BaseModel):
    event_id: int
    engagement_id: str
    event_type: EventType
    timestamp: datetime
    payload: EventPayload

    @model_validator(mode="after")
    def validate_payload_for_event_type(self) -> "AgencyEvent":
        expected_payloads = {
            EventType.AGENT_STATUS_CHANGED: AgentStatusPayload,
            EventType.MESSAGE_CREATED: MessageCreatedPayload,
            EventType.REPORT_SECTION_UPDATED: ReportSectionPayload,
            EventType.ENGAGEMENT_UPDATED: EngagementUpdatedPayload,
            EventType.ENGAGEMENT_COMPLETED: EngagementUpdatedPayload,
            EventType.ENGAGEMENT_FAILED: EngagementFailedPayload,
            EventType.ENGAGEMENT_CANCELLED: EngagementUpdatedPayload,
            EventType.STREAM_RESET: StreamResetPayload,
        }
        expected_payload = expected_payloads[self.event_type]
        if type(self.payload) is not expected_payload:
            raise ValueError("payload does not match event type")
        payload_status = getattr(self.payload, "status", None)
        if (
            self.event_type == EventType.ENGAGEMENT_COMPLETED
            and payload_status != EngagementStatus.COMPLETED
        ):
            raise ValueError("payload does not match event type")
        if (
            self.event_type == EventType.ENGAGEMENT_FAILED
            and payload_status != EngagementStatus.FAILED
        ):
            raise ValueError("payload does not match event type")
        if (
            self.event_type == EventType.ENGAGEMENT_CANCELLED
            and payload_status != EngagementStatus.CANCELLED
        ):
            raise ValueError("payload does not match event type")
        if (
            self.event_type == EventType.ENGAGEMENT_UPDATED
            and payload_status != EngagementStatus.ACTIVE
        ):
            raise ValueError("payload does not match event type")
        return self

    @classmethod
    def create(
        cls,
        event_id: int,
        engagement_id: str,
        event_type: EventType,
        payload: EventPayload,
    ) -> "AgencyEvent":
        return cls(
            event_id=event_id,
            engagement_id=engagement_id,
            event_type=event_type,
            timestamp=datetime.now(timezone.utc),
            payload=payload,
        )
