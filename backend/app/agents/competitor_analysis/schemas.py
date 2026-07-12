from typing import List, Optional

from pydantic import BaseModel, Field


class CompetitorAnalysisContext(BaseModel):
    objective: str = Field(min_length=10, max_length=1000)
    problem_statement: str = Field(min_length=10, max_length=1500)
    primary_customer: str = Field(min_length=3, max_length=1000)
    value_proposition: str = Field(min_length=10, max_length=1500)
    business_assumptions: List[str] = Field(min_length=1, max_length=20)
    revision_instruction: Optional[str] = Field(default=None, min_length=10, max_length=1500)


class CompetitorAlternative(BaseModel):
    name: str = Field(min_length=3, max_length=200)
    category: str = Field(min_length=3, max_length=200)
    current_workflow: str = Field(min_length=10, max_length=1000)
    strengths: List[str] = Field(min_length=1, max_length=10)
    weaknesses: List[str] = Field(min_length=1, max_length=10)


class CompetitorAnalysisOutput(BaseModel):
    landscape_summary: str = Field(min_length=10, max_length=1500)
    alternatives: List[CompetitorAlternative] = Field(min_length=1, max_length=12)
    market_gap: str = Field(min_length=10, max_length=1000)
    differentiation: List[str] = Field(min_length=1, max_length=10)
    risks: List[str] = Field(min_length=1, max_length=20)
    confidence: int = Field(ge=0, le=100)
    assumptions: List[str] = Field(min_length=1, max_length=20)
    open_questions: List[str] = Field(default_factory=list, max_length=20)
