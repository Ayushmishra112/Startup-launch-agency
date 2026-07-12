from typing import List, Optional

from pydantic import BaseModel, Field


class TechnicalArchitectContext(BaseModel):
    objective: str = Field(min_length=10, max_length=1000)
    mvp_outcome: str = Field(min_length=10, max_length=1500)
    user_stories: List[str] = Field(min_length=1, max_length=20)
    in_scope: List[str] = Field(min_length=1, max_length=20)
    success_metrics: List[str] = Field(min_length=1, max_length=10)
    constraints: List[str] = Field(default_factory=list, max_length=20)
    revision_instruction: Optional[str] = Field(default=None, min_length=10, max_length=1500)


class ArchitectureComponent(BaseModel):
    name: str = Field(min_length=3, max_length=200)
    responsibility: str = Field(min_length=10, max_length=1000)
    technology: str = Field(min_length=3, max_length=500)


class TechnicalArchitectOutput(BaseModel):
    architecture_summary: str = Field(min_length=10, max_length=1500)
    components: List[ArchitectureComponent] = Field(min_length=1, max_length=20)
    data_strategy: List[str] = Field(min_length=1, max_length=20)
    api_boundaries: List[str] = Field(min_length=1, max_length=20)
    deployment_plan: List[str] = Field(min_length=1, max_length=10)
    model_strategy: str = Field(min_length=10, max_length=1500)
    technical_risks: List[str] = Field(min_length=1, max_length=20)
    confidence: int = Field(ge=0, le=100)
    assumptions: List[str] = Field(min_length=1, max_length=20)
    open_questions: List[str] = Field(default_factory=list, max_length=20)
