from app.agents.competitor_analysis.prompt import COMPETITOR_ANALYSIS_SYSTEM_PROMPT
from app.agents.competitor_analysis.schemas import CompetitorAnalysisContext, CompetitorAnalysisOutput
from app.llm.service import StructuredGenerator


class CompetitorAnalysisAgent:
    def __init__(self, generator: StructuredGenerator) -> None:
        self._generator = generator

    async def run(self, context: CompetitorAnalysisContext) -> CompetitorAnalysisOutput:
        return await self._generator.generate(
            system_prompt=COMPETITOR_ANALYSIS_SYSTEM_PROMPT,
            context=context.model_dump(exclude_none=True),
            output_model=CompetitorAnalysisOutput,
        )
