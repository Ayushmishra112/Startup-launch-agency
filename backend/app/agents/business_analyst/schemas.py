from typing import List, Optional

from pydantic import BaseModel, Field


class BusinessAnalystContext(BaseModel):
    objective: str = Field(min_length=10, max_length=1000)
    problem_hypothesis: str = Field(min_length=10, max_length=1000)
    target_users: List[str] = Field(min_length=1, max_length=10)
    constraints: List[str] = Field(default_factory=list, max_length=20)
    success_definition: List[str] = Field(min_length=1, max_length=10)
    revision_instruction: Optional[str] = Field(default=None, min_length=10, max_length=1500)


class BusinessAnalystOutput(BaseModel):
    problem_statement: str = Field(min_length=10, max_length=1500)
    primary_customer: str = Field(min_length=3, max_length=1000)
    user_and_buyer_distinction: str = Field(min_length=10, max_length=1000)
    value_proposition: str = Field(min_length=10, max_length=1500)
    business_assumptions: List[str] = Field(min_length=1, max_length=20)
    business_goals: List[str] = Field(min_length=1, max_length=10)
    confidence: int = Field(ge=0, le=100)
    open_questions: List[str] = Field(default_factory=list, max_length=20)
