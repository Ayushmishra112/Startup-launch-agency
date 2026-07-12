from typing import Dict, List

from pydantic import Field

from app.agents.base import BaseAgentInput, BaseAgentOutput


class ReviewerInput(BaseAgentInput):
    draft_outputs: Dict[str, str] = Field(default_factory=dict)


class ReviewerPlaceholderOutput(BaseAgentOutput):
    issues: List[str] = Field(default_factory=list)
    approved: bool = False


def run_agent(payload: ReviewerInput) -> ReviewerPlaceholderOutput:
    return ReviewerPlaceholderOutput(
        agent="Reviewer",
        message="Use the engagement workflow for structured Reviewer execution.",
    )
