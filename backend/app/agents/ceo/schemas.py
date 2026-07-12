from typing import List, Literal

from pydantic import BaseModel, Field, model_validator

AgentKey = Literal[
    "business-analyst",
    "market-research",
    "competitor-analysis",
    "product-manager",
    "technical-architect",
    "go-to-market",
    "reviewer",
]


class CEOInput(BaseModel):
    startup_idea: str = Field(min_length=10, max_length=5000)
    constraints: List[str] = Field(default_factory=list, max_length=20)


class AgentAssignment(BaseModel):
    agent_key: AgentKey
    objective: str = Field(min_length=10, max_length=1000)
    required_context_fields: List[str] = Field(min_length=1, max_length=20)


class CEOOutput(BaseModel):
    engagement_title: str = Field(min_length=3, max_length=100)
    objective: str = Field(min_length=10, max_length=1000)
    problem_hypothesis: str = Field(min_length=10, max_length=1000)
    target_users: List[str] = Field(min_length=1, max_length=10)
    constraints: List[str] = Field(default_factory=list, max_length=20)
    success_definition: List[str] = Field(min_length=1, max_length=10)
    assignments: List[AgentAssignment] = Field(min_length=1, max_length=7)
    confidence: int = Field(ge=0, le=100)
    open_questions: List[str] = Field(default_factory=list, max_length=20)

    @model_validator(mode="after")
    def require_business_analyst_assignment(self) -> "CEOOutput":
        count = sum(
            assignment.agent_key == "business-analyst"
            for assignment in self.assignments
        )
        if count != 1:
            raise ValueError(
                "CEO output must contain exactly one business-analyst assignment"
            )
        return self


class CEOFinalArtifactContext(BaseModel):
    id: str
    artifact_type: str
    summary: str = Field(min_length=3, max_length=2000)
    confidence: int = Field(ge=0, le=100)


class CEOFinalContext(BaseModel):
    artifacts: List[CEOFinalArtifactContext] = Field(min_length=1, max_length=20)
    final_review_artifact_id: str
    review_assessment: str = Field(min_length=10, max_length=2000)
    unresolved_risks: List[str] = Field(default_factory=list, max_length=20)


class CEOActionItem(BaseModel):
    week: int = Field(ge=1, le=4)
    action: str = Field(min_length=10, max_length=1000)
    success_signal: str = Field(min_length=10, max_length=1000)
    source_artifact_ids: List[str] = Field(min_length=1, max_length=10)


class CEOFinalOutput(BaseModel):
    launch_decision: Literal["proceed", "proceed_with_conditions", "pause"]
    recommendation: str = Field(min_length=10, max_length=2000)
    key_decisions: List[str] = Field(min_length=1, max_length=10)
    unresolved_risks: List[str] = Field(default_factory=list, max_length=20)
    next_30_day_plan: List[CEOActionItem] = Field(min_length=1, max_length=12)
    confidence: int = Field(ge=0, le=100)
    source_artifact_ids: List[str] = Field(min_length=1, max_length=20)
    assumptions: List[str] = Field(default_factory=list, max_length=20)
    open_questions: List[str] = Field(default_factory=list, max_length=20)
