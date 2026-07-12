from typing import List, Optional

from pydantic import Field

from app.agents.base import BaseAgentInput, BaseAgentOutput


class GoToMarketInput(BaseAgentInput):
    launch_budget: Optional[float] = Field(default=None, ge=0)


class GoToMarketPlaceholderOutput(BaseAgentOutput):
    channels: List[str] = Field(default_factory=list)
    experiments: List[str] = Field(default_factory=list)


def run_agent(payload: GoToMarketInput) -> GoToMarketPlaceholderOutput:
    return GoToMarketPlaceholderOutput(
        agent="Go-To-Market Strategist",
        message="Use the engagement workflow for structured Go-To-Market execution.",
    )
