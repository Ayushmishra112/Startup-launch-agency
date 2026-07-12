from typing import List, Optional

from pydantic import Field

from app.agents.base import BaseAgentInput, BaseAgentOutput


class ProductManagerInput(BaseAgentInput):
    target_user: Optional[str] = None


class ProductManagerPlaceholderOutput(BaseAgentOutput):
    mvp_features: List[str] = Field(default_factory=list)
    roadmap: List[str] = Field(default_factory=list)


def run_agent(payload: ProductManagerInput) -> ProductManagerPlaceholderOutput:
    return ProductManagerPlaceholderOutput(
        agent="Product Manager",
        message="Use the engagement workflow for structured Product Manager execution.",
    )
