from typing import List, Optional

from pydantic import BaseModel, Field


class GoToMarketContext(BaseModel):
    primary_customer: str = Field(min_length=3, max_length=1000)
    value_proposition: str = Field(min_length=10, max_length=1500)
    market_segments: List[str] = Field(min_length=1, max_length=10)
    differentiation: List[str] = Field(min_length=1, max_length=10)
    mvp_outcome: str = Field(min_length=10, max_length=1500)
    in_scope: List[str] = Field(min_length=1, max_length=20)
    success_metrics: List[str] = Field(min_length=1, max_length=10)
    constraints: List[str] = Field(default_factory=list, max_length=20)
    revision_instruction: Optional[str] = Field(default=None, min_length=10, max_length=1500)


class LaunchExperiment(BaseModel):
    name: str = Field(min_length=3, max_length=200)
    hypothesis: str = Field(min_length=10, max_length=1000)
    metric: str = Field(min_length=10, max_length=500)


class GoToMarketOutput(BaseModel):
    ideal_customer_profile: str = Field(min_length=10, max_length=1500)
    positioning: str = Field(min_length=10, max_length=1500)
    pricing_hypotheses: List[str] = Field(min_length=1, max_length=10)
    channels: List[str] = Field(min_length=1, max_length=10)
    launch_plan: List[str] = Field(min_length=1, max_length=12)
    experiments: List[LaunchExperiment] = Field(min_length=1, max_length=10)
    growth_loops: List[str] = Field(min_length=1, max_length=10)
    risks: List[str] = Field(min_length=1, max_length=20)
    confidence: int = Field(ge=0, le=100)
    assumptions: List[str] = Field(min_length=1, max_length=20)
    open_questions: List[str] = Field(default_factory=list, max_length=20)
