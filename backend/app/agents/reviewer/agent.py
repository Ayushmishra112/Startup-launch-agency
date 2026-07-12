from app.agents.reviewer.prompt import REVIEWER_SYSTEM_PROMPT
from app.agents.reviewer.schemas import ReviewerContext, ReviewerOutput
from app.llm.service import StructuredGenerator


class ReviewerAgent:
    def __init__(self, generator: StructuredGenerator) -> None:
        self._generator = generator

    async def run(self, context: ReviewerContext) -> ReviewerOutput:
        return await self._generator.generate(
            system_prompt=REVIEWER_SYSTEM_PROMPT,
            context=context.model_dump(),
            output_model=ReviewerOutput,
        )
