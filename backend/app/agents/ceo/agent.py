from app.agents.ceo.prompt import CEO_SYNTHESIS_SYSTEM_PROMPT, CEO_SYSTEM_PROMPT
from app.agents.ceo.schemas import CEOFinalContext, CEOFinalOutput, CEOInput, CEOOutput
from app.llm.service import StructuredGenerator


class CEOAgent:
    def __init__(self, generator: StructuredGenerator) -> None:
        self._generator = generator

    async def run(self, payload: CEOInput) -> CEOOutput:
        return await self._generator.generate(
            system_prompt=CEO_SYSTEM_PROMPT,
            context={
                "startup_idea": payload.startup_idea,
                "constraints": payload.constraints,
            },
            output_model=CEOOutput,
        )

    async def synthesize(self, context: CEOFinalContext) -> CEOFinalOutput:
        return await self._generator.generate(
            system_prompt=CEO_SYNTHESIS_SYSTEM_PROMPT,
            context=context.model_dump(),
            output_model=CEOFinalOutput,
        )
