from typing import List, Optional

from pydantic import BaseModel, Field


class MarketResearchContext(BaseModel):
    objective: str = Field(min_length=10, max_length=1000)
    problem_statement: str = Field(min_length=10, max_length=1500)
    target_users: List[str] = Field(min_length=1, max_length=10)
    primary_customer: str = Field(min_length=3, max_length=1000)
    business_assumptions: List[str] = Field(min_length=1, max_length=20)
    revision_instruction: Optional[str] = Field(default=None, min_length=10, max_length=1500)


class MarketSegment(BaseModel):
    name: str = Field(min_length=3, max_length=200)
    pain: str = Field(min_length=10, max_length=1000)
    why_now: str = Field(min_length=10, max_length=1000)


class MarketResearchOutput(BaseModel):
    market_summary: str = Field(min_length=10, max_length=1500)
    segments: List[MarketSegment] = Field(min_length=1, max_length=10)
    demand_signals: List[str] = Field(min_length=1, max_length=20)
    market_sizing_hypothesis: str = Field(min_length=10, max_length=1500)
    trends: List[str] = Field(default_factory=list, max_length=20)
    risks: List[str] = Field(min_length=1, max_length=20)
    confidence: int = Field(ge=0, le=100)
    assumptions: List[str] = Field(min_length=1, max_length=20)
    open_questions: List[str] = Field(default_factory=list, max_length=20)
    evidence_notes: List[str] = Field(min_length=1, max_length=20)
