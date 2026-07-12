from app.agents.product_manager.prompt import PRODUCT_MANAGER_SYSTEM_PROMPT
from app.agents.product_manager.schemas import ProductManagerContext, ProductManagerOutput
from app.llm.service import StructuredGenerator


class ProductManagerAgent:
    def __init__(self, generator: StructuredGenerator) -> None:
        self._generator = generator

    async def run(self, context: ProductManagerContext) -> ProductManagerOutput:
        return await self._generator.generate(
            system_prompt=PRODUCT_MANAGER_SYSTEM_PROMPT,
            context=context.model_dump(exclude_none=True),
            output_model=ProductManagerOutput,
        )
