from enum import Enum


class EngagementStatus(str, Enum):
    ACTIVE = "active"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class AgentStatus(str, Enum):
    WAITING = "waiting"
    WORKING = "working"
    COMPLETED = "completed"
    ERROR = "error"


class ReportSectionStatus(str, Enum):
    QUEUED = "queued"
    DRAFTING = "drafting"
    READY = "ready"
    REVIEW = "review"
