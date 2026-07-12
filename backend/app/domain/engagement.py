from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field

from app.domain.enums import AgentStatus, EngagementStatus, ReportSectionStatus


class AgentState(BaseModel):
    id: str
    initials: str
    name: str
    title: str
    status: AgentStatus = AgentStatus.WAITING
    current_task: str = "Waiting for assignment"
    confidence: Optional[int] = Field(default=None, ge=0, le=100)


class DiscussionMessage(BaseModel):
    id: str
    sender_id: str
    sender_name: str
    sender_title: str
    initials: str
    kind: str
    timestamp: datetime
    message: str
    reference: Optional[str] = None


class ReportSectionState(BaseModel):
    id: str
    number: str
    title: str
    owner: str
    status: ReportSectionStatus = ReportSectionStatus.QUEUED
    summary: str = "Waiting for the assigned specialist."
    highlights: List[str] = Field(default_factory=list)
    confidence: Optional[int] = Field(default=None, ge=0, le=100)
    updated_at: Optional[datetime] = None


class AgentArtifact(BaseModel):
    id: str
    agent_id: str
    artifact_type: str
    version: int = Field(default=1, ge=1)
    created_at: datetime
    source_artifact_ids: List[str] = Field(default_factory=list)
    payload: Dict[str, Any]


AGENCY_CATALOG = [
    ("ceo", "MC", "Mara Chen", "Engagement CEO"),
    ("business-analyst", "TB", "Theo Brooks", "Business Analyst"),
    ("market-research", "AN", "Amara Nwosu", "Market Research"),
    ("competitor-analysis", "KL", "Kai Laurent", "Competitive Intelligence"),
    ("product-manager", "SP", "Sofia Patel", "Product Strategy"),
    ("technical-architect", "JO", "Jonas Okafor", "Technical Architecture"),
    ("go-to-market", "ER", "Elena Rossi", "Go-to-Market"),
    ("reviewer", "RH", "Rowan Hale", "Quality & Review"),
]

REPORT_CATALOG = [
    ("business", "01", "Business thesis", "Theo Brooks"),
    ("market", "02", "Market intelligence", "Amara Nwosu"),
    ("competition", "03", "Competitive position", "Kai Laurent"),
    ("product", "04", "MVP definition", "Sofia Patel"),
    ("technical", "05", "Technical blueprint", "Jonas Okafor"),
    ("gtm", "06", "Go-to-market", "Elena Rossi"),
    ("review", "07", "Independent review", "Rowan Hale"),
]


class EngagementSnapshot(BaseModel):
    id: str
    client: str
    idea: str
    status: EngagementStatus
    phase: str
    created_at: datetime
    updated_at: datetime
    completed_sections: int = 0
    total_sections: int = 7
    last_event_id: int = 0
    agents: Dict[str, AgentState]
    messages: List[DiscussionMessage] = Field(default_factory=list)
    artifacts: List[AgentArtifact] = Field(default_factory=list)
    report_sections: List[ReportSectionState]

    @classmethod
    def create(cls, engagement_id: str, idea: str) -> "EngagementSnapshot":
        now = datetime.now(timezone.utc)
        agents = {
            agent_id: AgentState(
                id=agent_id,
                initials=initials,
                name=name,
                title=title,
                status=AgentStatus.WORKING if agent_id == "ceo" else AgentStatus.WAITING,
                current_task="Preparing the project brief" if agent_id == "ceo" else "Waiting for assignment",
            )
            for agent_id, initials, name, title in AGENCY_CATALOG
        }
        sections = [
            ReportSectionState(id=section_id, number=number, title=title, owner=owner)
            for section_id, number, title, owner in REPORT_CATALOG
        ]
        return cls(
            id=engagement_id,
            client="New engagement",
            idea=idea,
            status=EngagementStatus.ACTIVE,
            phase="Project intake",
            created_at=now,
            updated_at=now,
            agents=agents,
            report_sections=sections,
        )
