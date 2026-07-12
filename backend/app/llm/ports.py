from dataclasses import dataclass
from typing import Any, Dict, Mapping, Optional, Protocol


@dataclass(frozen=True)
class StructuredGenerationRequest:
    system_prompt: str
    context: Mapping[str, Any]
    schema_name: str
    json_schema: Dict[str, Any]
    correction: Optional[str] = None


class StructuredGenerationClient(Protocol):
    async def generate(
        self, request: StructuredGenerationRequest
    ) -> Mapping[str, Any]:
        ...
