from fastapi import APIRouter

from app.agents.competitor_analysis.compat import (
    CompetitorAnalysisInput,
    CompetitorAnalysisPlaceholderOutput,
    run_agent,
)

router = APIRouter(tags=["Competitor Analysis Agent"])


@router.post("/competitor-analysis", response_model=CompetitorAnalysisPlaceholderOutput)
def execute(payload: CompetitorAnalysisInput) -> CompetitorAnalysisPlaceholderOutput:
    return run_agent(payload)
