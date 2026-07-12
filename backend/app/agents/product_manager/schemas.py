from typing import List, Literal, Optional

from pydantic import BaseModel, Field


class ProductManagerContext(BaseModel):
    objective: str = Field(min_length=10, max_length=1000)
    primary_customer: str = Field(min_length=3, max_length=1000)
    value_proposition: str = Field(min_length=10, max_length=1500)
    business_goals: List[str] = Field(min_length=1, max_length=10)
    market_segments: List[str] = Field(min_length=1, max_length=10)
    demand_signals: List[str] = Field(min_length=1, max_length=20)
    market_gap: str = Field(min_length=10, max_length=1000)
    differentiation: List[str] = Field(min_length=1, max_length=10)
    constraints: List[str] = Field(default_factory=list, max_length=20)
    revision_instruction: Optional[str] = Field(default=None, min_length=10, max_length=1500)


class UserStory(BaseModel):
    persona: str = Field(min_length=3, max_length=200)
    need: str = Field(min_length=10, max_length=1000)
    outcome: str = Field(min_length=10, max_length=1000)
    priority: Literal["must", "should", "could"]


class ProductManagerOutput(BaseModel):
    product_thesis: str = Field(min_length=10, max_length=1500)
    mvp_outcome: str = Field(min_length=10, max_length=1500)
    user_stories: List[UserStory] = Field(min_length=1, max_length=20)
    in_scope: List[str] = Field(min_length=1, max_length=20)
    out_of_scope: List[str] = Field(min_length=1, max_length=20)
    roadmap: List[str] = Field(min_length=1, max_length=10)
    success_metrics: List[str] = Field(min_length=1, max_length=10)
    risks: List[str] = Field(min_length=1, max_length=20)
    confidence: int = Field(ge=0, le=100)
    assumptions: List[str] = Field(min_length=1, max_length=20)
    open_questions: List[str] = Field(default_factory=list, max_length=20)
