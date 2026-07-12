from fastapi import APIRouter

from app.agents.market_research.compat import (
    MarketResearchInput,
    MarketResearchPlaceholderOutput,
    run_agent,
)

router = APIRouter(tags=["Market Research Agent"])


@router.post("/market-research", response_model=MarketResearchPlaceholderOutput)
def execute(payload: MarketResearchInput) -> MarketResearchPlaceholderOutput:
    return run_agent(payload)
