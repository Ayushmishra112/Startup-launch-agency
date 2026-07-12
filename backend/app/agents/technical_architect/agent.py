from app.agents.technical_architect.prompt import TECHNICAL_ARCHITECT_SYSTEM_PROMPT
from app.agents.technical_architect.schemas import TechnicalArchitectContext, TechnicalArchitectOutput
from app.llm.service import StructuredGenerator


class TechnicalArchitectAgent:
    def __init__(self, generator: StructuredGenerator) -> None:
        self._generator = generator

    async def run(self, context: TechnicalArchitectContext) -> TechnicalArchitectOutput:
        return await self._generator.generate(
            system_prompt=TECHNICAL_ARCHITECT_SYSTEM_PROMPT,
            context=context.model_dump(exclude_none=True),
            output_model=TechnicalArchitectOutput,
        )
