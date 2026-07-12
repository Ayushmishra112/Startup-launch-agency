from fastapi import APIRouter

from app.agents.product_manager.compat import (
    ProductManagerInput,
    ProductManagerPlaceholderOutput,
    run_agent,
)

router = APIRouter(tags=["Product Manager Agent"])


@router.post("/product-manager", response_model=ProductManagerPlaceholderOutput)
def execute(payload: ProductManagerInput) -> ProductManagerPlaceholderOutput:
    return run_agent(payload)
