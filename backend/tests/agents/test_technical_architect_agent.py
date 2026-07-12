import asyncio

from app.agents.technical_architect.agent import TechnicalArchitectAgent
from app.agents.technical_architect.prompt import TECHNICAL_ARCHITECT_SYSTEM_PROMPT
from app.agents.technical_architect.schemas import (
    TechnicalArchitectContext,
    TechnicalArchitectOutput,
)
from app.infrastructure.llm.fake import FakeStructuredClient
from app.llm.service import StructuredGenerator


def test_architect_agent_receives_product_scope_without_marketing_context() -> None:
    async def scenario() -> None:
        response = {
            "architecture_summary": "A modular web application separates tutoring workflow, model access, and learning telemetry.",
            "components": [
                {
                    "name": "Guided practice service",
                    "responsibility": "Manage worked-example sessions and mastery checkpoints.",
                    "technology": "FastAPI application service with typed domain contracts.",
                }
            ],
            "data_strategy": ["Store course content references and session telemetry separately"],
            "api_boundaries": ["Typed tutoring-session API", "Provider-neutral model gateway"],
            "deployment_plan": ["Single-region managed deployment for the pilot"],
            "model_strategy": "Use a provider-neutral structured generation boundary and evaluate tutoring quality before model optimization.",
            "technical_risks": ["Incorrect guidance may undermine trust"],
            "confidence": 78,
            "assumptions": ["Pilot traffic fits a single application deployment"],
            "open_questions": ["What course-content licensing constraints apply?"],
        }
        client = FakeStructuredClient({"TechnicalArchitectOutput": response})
        agent = TechnicalArchitectAgent(StructuredGenerator(client))
        context = TechnicalArchitectContext(
            objective="Validate whether guided practice improves concept mastery.",
            mvp_outcome="A student completes a guided worked-example session.",
            user_stories=["Student practices without receiving the answer immediately"],
            in_scope=["One course", "Guided examples", "Session telemetry"],
            success_metrics=["Weekly guided-session completion"],
            constraints=["Optimize for a fast pilot"],
        )

        result = await agent.run(context)

        assert isinstance(result, TechnicalArchitectOutput)
        assert result.components[0].name == "Guided practice service"
        assert client.requests[0].context == context.model_dump(exclude_none=True)
        assert "channels" not in client.requests[0].context
        assert "pricing" not in client.requests[0].context

    asyncio.run(scenario())


def test_architect_prompt_preserves_product_scope() -> None:
    normalized = TECHNICAL_ARCHITECT_SYSTEM_PROMPT.lower()
    assert "do not expand product scope" in normalized
    assert "do not create go-to-market" in normalized
