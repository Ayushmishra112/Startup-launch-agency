from app.agents.business_analyst.prompt import BUSINESS_ANALYST_SYSTEM_PROMPT
from app.agents.business_analyst.schemas import (
    BusinessAnalystContext,
    BusinessAnalystOutput,
)
from app.llm.service import StructuredGenerator


class BusinessAnalystAgent:
    def __init__(self, generator: StructuredGenerator) -> None:
        self._generator = generator

    async def run(
        self, context: BusinessAnalystContext
    ) -> BusinessAnalystOutput:
        return await self._generator.generate(
            system_prompt=BUSINESS_ANALYST_SYSTEM_PROMPT,
            context=context.model_dump(exclude_none=True),
            output_model=BusinessAnalystOutput,
        )
