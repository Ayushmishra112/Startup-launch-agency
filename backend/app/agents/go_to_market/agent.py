from app.agents.go_to_market.prompt import GO_TO_MARKET_SYSTEM_PROMPT
from app.agents.go_to_market.schemas import GoToMarketContext, GoToMarketOutput
from app.llm.service import StructuredGenerator


class GoToMarketAgent:
    def __init__(self, generator: StructuredGenerator) -> None:
        self._generator = generator

    async def run(self, context: GoToMarketContext) -> GoToMarketOutput:
        return await self._generator.generate(
            system_prompt=GO_TO_MARKET_SYSTEM_PROMPT,
            context=context.model_dump(exclude_none=True),
            output_model=GoToMarketOutput,
        )
