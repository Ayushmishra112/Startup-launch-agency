from typing import List, Optional

from pydantic import Field

from app.agents.base import BaseAgentInput, BaseAgentOutput


class BusinessAnalystInput(BaseAgentInput):
    business_context: Optional[str] = None


class BusinessAnalystPlaceholderOutput(BaseAgentOutput):
    value_propositions: List[str] = Field(default_factory=list)
    risks: List[str] = Field(default_factory=list)


def run_agent(payload: BusinessAnalystInput) -> BusinessAnalystPlaceholderOutput:
    return BusinessAnalystPlaceholderOutput(
        agent="Business Analyst",
        message="Use the engagement workflow for structured Business Analyst execution.",
    )
