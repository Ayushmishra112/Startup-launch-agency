from app.core.config import Settings
from app.infrastructure.llm.fake import FakeStructuredClient
from app.infrastructure.llm.fake_responses import DEFAULT_FAKE_RESPONSES
from app.infrastructure.llm.openai_compatible import OpenAICompatibleClient
from app.llm.ports import StructuredGenerationClient


def build_structured_client(settings: Settings) -> StructuredGenerationClient:
    if settings.llm_provider == "fake":
        return FakeStructuredClient(DEFAULT_FAKE_RESPONSES)
    if settings.llm_provider == "openai-compatible":
        if settings.llm_api_key is None or not settings.llm_model:
            raise ValueError(
                "AGENCY_LLM_API_KEY and AGENCY_LLM_MODEL are required for openai-compatible mode"
            )
        return OpenAICompatibleClient(
            api_key=settings.llm_api_key.get_secret_value(),
            model=settings.llm_model,
            base_url=settings.llm_base_url,
            timeout=settings.llm_timeout_seconds,
        )
    raise ValueError("Unsupported LLM provider: {}".format(settings.llm_provider))
