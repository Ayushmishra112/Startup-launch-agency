from typing import List, Optional

from pydantic import Field

from app.agents.base import BaseAgentInput, BaseAgentOutput


class MarketResearchInput(BaseAgentInput):
    geography: Optional[str] = None


class MarketResearchPlaceholderOutput(BaseAgentOutput):
    market_size: Optional[str] = None
    trends: List[str] = Field(default_factory=list)


def run_agent(payload: MarketResearchInput) -> MarketResearchPlaceholderOutput:
    return MarketResearchPlaceholderOutput(
        agent="Market Research",
        message="Use the engagement workflow for structured Market Research execution.",
    )
