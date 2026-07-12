class LLMError(Exception):
    """Base error for structured generation failures."""


class ProviderError(LLMError):
    """The configured model provider could not produce a response."""


class StructuredOutputError(LLMError):
    """Provider output could not satisfy the requested schema."""
