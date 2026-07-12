from fastapi import APIRouter

from app.agents.business_analyst.compat import (
    BusinessAnalystInput,
    BusinessAnalystPlaceholderOutput,
    run_agent,
)

router = APIRouter(tags=["Business Analyst"])


@router.post("/business-analyst", response_model=BusinessAnalystPlaceholderOutput)
def execute(payload: BusinessAnalystInput) -> BusinessAnalystPlaceholderOutput:
    return run_agent(payload)
