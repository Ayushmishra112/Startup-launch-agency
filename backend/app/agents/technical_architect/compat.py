from typing import Dict, List

from pydantic import Field

from app.agents.base import BaseAgentInput, BaseAgentOutput


class TechnicalArchitectInput(BaseAgentInput):
    constraints: Dict[str, str] = Field(default_factory=dict)


class TechnicalArchitectPlaceholderOutput(BaseAgentOutput):
    components: List[str] = Field(default_factory=list)
    risks: List[str] = Field(default_factory=list)


def run_agent(payload: TechnicalArchitectInput) -> TechnicalArchitectPlaceholderOutput:
    return TechnicalArchitectPlaceholderOutput(
        agent="Technical Architect",
        message="Use the engagement workflow for structured Technical Architect execution.",
    )
