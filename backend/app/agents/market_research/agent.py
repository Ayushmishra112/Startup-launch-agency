from app.agents.market_research.prompt import MARKET_RESEARCH_SYSTEM_PROMPT
from app.agents.market_research.schemas import MarketResearchContext, MarketResearchOutput
from app.llm.service import StructuredGenerator


class MarketResearchAgent:
    def __init__(self, generator: StructuredGenerator) -> None:
        self._generator = generator

    async def run(self, context: MarketResearchContext) -> MarketResearchOutput:
        return await self._generator.generate(
            system_prompt=MARKET_RESEARCH_SYSTEM_PROMPT,
            context=context.model_dump(exclude_none=True),
            output_model=MarketResearchOutput,
        )
