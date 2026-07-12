from typing import List, Literal

from pydantic import BaseModel, Field, model_validator

RevisionTarget = Literal[
    "business-analyst",
    "market-research",
    "competitor-analysis",
    "product-manager",
    "technical-architect",
    "go-to-market",
]


class ReviewArtifactContext(BaseModel):
    id: str
    agent_id: str
    artifact_type: str
    version: int = Field(ge=1)
    source_artifact_ids: List[str] = Field(default_factory=list)
    summary: str = Field(min_length=3, max_length=2000)
    confidence: int = Field(ge=0, le=100)
    assumptions: List[str] = Field(default_factory=list, max_length=20)
    open_questions: List[str] = Field(default_factory=list, max_length=20)
    risks: List[str] = Field(default_factory=list, max_length=20)


class ReviewerContext(BaseModel):
    review_round: Literal[1, 2]
    artifacts: List[ReviewArtifactContext] = Field(min_length=1, max_length=20)


class ReviewFinding(BaseModel):
    id: str
    severity: Literal["blocking", "major", "minor"]
    category: Literal["contradiction", "evidence_gap", "scope_mismatch", "dependency", "risk"]
    description: str = Field(min_length=10, max_length=1500)
    artifact_ids: List[str] = Field(min_length=1, max_length=10)


class RevisionRequest(BaseModel):
    id: str
    target_agent: RevisionTarget
    target_artifact_id: str
    instruction: str = Field(min_length=10, max_length=1500)
    severity: Literal["blocking", "major", "minor"]


class ReviewerOutput(BaseModel):
    status: Literal["approved", "revision_required"]
    executive_assessment: str = Field(min_length=10, max_length=2000)
    findings: List[ReviewFinding] = Field(default_factory=list, max_length=30)
    revision_requests: List[RevisionRequest] = Field(default_factory=list, max_length=6)
    unresolved_risks: List[str] = Field(default_factory=list, max_length=20)
    confidence: int = Field(ge=0, le=100)
    assumptions: List[str] = Field(default_factory=list, max_length=20)
    open_questions: List[str] = Field(default_factory=list, max_length=20)

    @model_validator(mode="after")
    def validate_revision_status(self) -> "ReviewerOutput":
        if self.status == "revision_required" and not self.revision_requests:
            raise ValueError("revision_required requires at least one revision request")
        if self.status == "approved" and self.revision_requests:
            raise ValueError("approved review cannot include revision requests")
        targets = [request.target_agent for request in self.revision_requests]
        if len(targets) != len(set(targets)):
            raise ValueError("provide one consolidated revision request per target")
        return self
