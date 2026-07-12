from fastapi import APIRouter

from app.agents.technical_architect.compat import (
    TechnicalArchitectInput,
    TechnicalArchitectPlaceholderOutput,
    run_agent,
)

router = APIRouter(tags=["Technical Architect Agent"])


@router.post("/technical-architect", response_model=TechnicalArchitectPlaceholderOutput)
def execute(payload: TechnicalArchitectInput) -> TechnicalArchitectPlaceholderOutput:
    return run_agent(payload)
