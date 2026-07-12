import asyncio
from typing import List

import pytest
from pydantic import BaseModel, Field

from app.llm.errors import ProviderError, StructuredOutputError
from app.llm.ports import StructuredGenerationRequest
from app.llm.service import StructuredGenerator


class ExampleOutput(BaseModel):
    summary: str = Field(min_length=5)
    confidence: int = Field(ge=0, le=100)


class SequencedClient:
    def __init__(self, responses: List[object]) -> None:
        self.responses = responses
        self.requests: List[StructuredGenerationRequest] = []

    async def generate(self, request: StructuredGenerationRequest):
        self.requests.append(request)
        response = self.responses.pop(0)
        if isinstance(response, Exception):
            raise response
        return response


def test_structured_generator_validates_provider_output() -> None:
    async def scenario() -> None:
        client = SequencedClient([{"summary": "Focused outcome", "confidence": 88}])
        generator = StructuredGenerator(client)

        result = await generator.generate(
            system_prompt="Return a structured assessment.",
            context={"idea": "A workflow assistant"},
            output_model=ExampleOutput,
        )

        assert result == ExampleOutput(summary="Focused outcome", confidence=88)
        assert client.requests[0].schema_name == "ExampleOutput"
        assert client.requests[0].json_schema["type"] == "object"
        assert client.requests[0].correction is None

    asyncio.run(scenario())


def test_structured_generator_retries_once_with_validation_feedback() -> None:
    async def scenario() -> None:
        client = SequencedClient(
            [
                {"summary": "bad", "confidence": 130},
                {"summary": "Corrected assessment", "confidence": 76},
            ]
        )
        generator = StructuredGenerator(client, validation_retries=1)

        result = await generator.generate(
            system_prompt="Return a structured assessment.",
            context={"idea": "A workflow assistant"},
            output_model=ExampleOutput,
        )

        assert result.confidence == 76
        assert len(client.requests) == 2
        assert "validation" in (client.requests[1].correction or "").lower()

    asyncio.run(scenario())


def test_structured_generator_raises_after_validation_retry_is_exhausted() -> None:
    async def scenario() -> None:
        client = SequencedClient(
            [
                {"summary": "bad", "confidence": 130},
                {"summary": "bad", "confidence": -1},
            ]
        )
        generator = StructuredGenerator(client, validation_retries=1)

        with pytest.raises(StructuredOutputError, match="failed schema validation"):
            await generator.generate(
                system_prompt="Return a structured assessment.",
                context={"idea": "A workflow assistant"},
                output_model=ExampleOutput,
            )

        assert len(client.requests) == 2

    asyncio.run(scenario())


def test_structured_generator_does_not_hide_provider_errors() -> None:
    async def scenario() -> None:
        client = SequencedClient([ProviderError("provider unavailable")])
        generator = StructuredGenerator(client, validation_retries=1)

        with pytest.raises(ProviderError, match="provider unavailable"):
            await generator.generate(
                system_prompt="Return a structured assessment.",
                context={"idea": "A workflow assistant"},
                output_model=ExampleOutput,
            )

        assert len(client.requests) == 1

    asyncio.run(scenario())
