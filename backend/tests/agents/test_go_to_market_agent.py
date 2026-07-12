import asyncio

from app.agents.go_to_market.agent import GoToMarketAgent
from app.agents.go_to_market.prompt import GO_TO_MARKET_SYSTEM_PROMPT
from app.agents.go_to_market.schemas import GoToMarketContext, GoToMarketOutput
from app.infrastructure.llm.fake import FakeStructuredClient
from app.llm.service import StructuredGenerator


def test_gtm_agent_receives_customer_and_product_context_without_architecture() -> None:
    async def scenario() -> None:
        response = {
            "ideal_customer_profile": "Engineering students in gateway courses who repeatedly seek help applying difficult concepts.",
            "positioning": "Build problem-solving mastery through guided practice rather than direct answer generation.",
            "pricing_hypotheses": ["Test a student subscription only after repeated use is demonstrated"],
            "channels": ["Course communities", "Student engineering organizations", "Tutor partnerships"],
            "launch_plan": ["Recruit one-course concierge cohort", "Measure repeat use", "Test willingness to pay"],
            "experiments": [
                {
                    "name": "Gateway-course concierge cohort",
                    "hypothesis": "Students will complete multiple guided sessions in one week.",
                    "metric": "Repeat guided-session completion within seven days.",
                }
            ],
            "growth_loops": ["Students share course-specific practice sets with classmates"],
            "risks": ["Direct-answer tools may be easier to adopt"],
            "confidence": 69,
            "assumptions": ["Course communities can recruit the first cohort"],
            "open_questions": ["Which course community has the highest concentration of pain?"],
        }
        client = FakeStructuredClient({"GoToMarketOutput": response})
        agent = GoToMarketAgent(StructuredGenerator(client))
        context = GoToMarketContext(
            primary_customer="Engineering students in gateway courses",
            value_proposition="Course-aware guided practice that builds transferable skill.",
            market_segments=["Students in gateway engineering courses"],
            differentiation=["Measure mastery through repeated guided practice"],
            mvp_outcome="A student completes a guided worked-example session.",
            in_scope=["One course", "Guided examples"],
            success_metrics=["Repeat use within seven days"],
            constraints=["Validate before scaling"],
        )

        result = await agent.run(context)

        assert isinstance(result, GoToMarketOutput)
        assert result.experiments[0].metric.startswith("Repeat")
        assert client.requests[0].context == context.model_dump(exclude_none=True)
        assert "components" not in client.requests[0].context
        assert "deployment_plan" not in client.requests[0].context

    asyncio.run(scenario())


def test_gtm_prompt_keeps_pricing_as_hypothesis() -> None:
    normalized = GO_TO_MARKET_SYSTEM_PROMPT.lower()
    assert "pricing hypotheses" in normalized
    assert "do not design technical architecture" in normalized
