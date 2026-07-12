from fastapi import APIRouter

from app.agents.go_to_market.compat import (
    GoToMarketInput,
    GoToMarketPlaceholderOutput,
    run_agent,
)

router = APIRouter(tags=["Go-To-Market Strategist"])


@router.post("/go-to-market", response_model=GoToMarketPlaceholderOutput)
def execute(payload: GoToMarketInput) -> GoToMarketPlaceholderOutput:
    return run_agent(payload)
