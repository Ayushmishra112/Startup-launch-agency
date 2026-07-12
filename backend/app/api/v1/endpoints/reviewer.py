from fastapi import APIRouter

from app.agents.reviewer.compat import (
    ReviewerInput,
    ReviewerPlaceholderOutput,
    run_agent,
)

router = APIRouter(tags=["Reviewer Agent"])


@router.post("/reviewer", response_model=ReviewerPlaceholderOutput)
def execute(payload: ReviewerInput) -> ReviewerPlaceholderOutput:
    return run_agent(payload)
