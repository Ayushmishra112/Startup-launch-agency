from fastapi import APIRouter

from app.api.v1.endpoints import (
    business_analyst,
    competitor_analysis,
    engagements,
    events,
    go_to_market,
    market_research,
    product_manager,
    reviewer,
    technical_architect,
)

api_router = APIRouter()
api_router.include_router(engagements.router)
api_router.include_router(events.router)
api_router.include_router(business_analyst.router, prefix="/agents")
api_router.include_router(market_research.router, prefix="/agents")
api_router.include_router(competitor_analysis.router, prefix="/agents")
api_router.include_router(product_manager.router, prefix="/agents")
api_router.include_router(technical_architect.router, prefix="/agents")
api_router.include_router(go_to_market.router, prefix="/agents")
api_router.include_router(reviewer.router, prefix="/agents")
