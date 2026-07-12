from typing import Any, Dict, Optional, Type, TypeVar

from pydantic import BaseModel, ValidationError

from app.llm.errors import StructuredOutputError
from app.llm.ports import StructuredGenerationClient, StructuredGenerationRequest

OutputModel = TypeVar("OutputModel", bound=BaseModel)


class StructuredGenerator:
    def __init__(
        self, client: StructuredGenerationClient, validation_retries: int = 1
    ) -> None:
        if validation_retries < 0:
            raise ValueError("validation_retries must be non-negative")
        self._client = client
        self._validation_retries = validation_retries

    async def generate(
        self,
        system_prompt: str,
        context: Dict[str, Any],
        output_model: Type[OutputModel],
    ) -> OutputModel:
        correction: Optional[str] = None
        last_error: Optional[ValidationError] = None

        for _ in range(self._validation_retries + 1):
            request = StructuredGenerationRequest(
                system_prompt=system_prompt,
                context=context,
                schema_name=output_model.__name__,
                json_schema=output_model.model_json_schema(),
                correction=correction,
            )
            raw_output = await self._client.generate(request)
            try:
                return output_model.model_validate(raw_output)
            except ValidationError as error:
                last_error = error
                correction = (
                    "Previous output failed schema validation. Return corrected JSON only. "
                    "Validation errors: {}".format(error.json())
                )

        raise StructuredOutputError(
            "Provider output failed schema validation after retry"
        ) from last_error
