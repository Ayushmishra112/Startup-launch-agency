from copy import deepcopy
from typing import Any, Callable, Dict, List, Mapping, Union

from app.llm.errors import ProviderError
from app.llm.ports import StructuredGenerationRequest

FakeResponse = Union[
    Mapping[str, Any],
    Callable[[StructuredGenerationRequest], Mapping[str, Any]],
]


class FakeStructuredClient:
    def __init__(self, responses: Mapping[str, FakeResponse]) -> None:
        self._responses = deepcopy(dict(responses))
        self.requests: List[StructuredGenerationRequest] = []

    async def generate(
        self, request: StructuredGenerationRequest
    ) -> Mapping[str, Any]:
        self.requests.append(request)
        response = self._responses.get(request.schema_name)
        if response is None:
            raise ProviderError(
                "No fake structured response registered for {}".format(
                    request.schema_name
                )
            )
        result = response(request) if callable(response) else response
        return deepcopy(dict(result))
