from typing import List

from pydantic import Field

from app.agents.base import BaseAgentInput, BaseAgentOutput


class CompetitorAnalysisInput(BaseAgentInput):
    known_competitors: List[str] = Field(default_factory=list)


class CompetitorAnalysisPlaceholderOutput(BaseAgentOutput):
    competitors: List[str] = Field(default_factory=list)
    differentiators: List[str] = Field(default_factory=list)


def run_agent(payload: CompetitorAnalysisInput) -> CompetitorAnalysisPlaceholderOutput:
    return CompetitorAnalysisPlaceholderOutput(
        agent="Competitor Analysis",
        message="Use the engagement workflow for structured Competitor Analysis execution.",
    )
