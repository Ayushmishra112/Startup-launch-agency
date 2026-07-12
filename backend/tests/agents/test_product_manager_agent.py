import asyncio

from app.agents.product_manager.agent import ProductManagerAgent
from app.agents.product_manager.prompt import PRODUCT_MANAGER_SYSTEM_PROMPT
from app.agents.product_manager.schemas import ProductManagerContext, ProductManagerOutput
from app.infrastructure.llm.fake import FakeStructuredClient
from app.llm.service import StructuredGenerator


def test_product_manager_agent_consumes_only_approved_business_and_market_slices() -> None:
    async def scenario() -> None:
        response = {
            "product_thesis": "Guided practice should prove mastery in one gateway engineering course.",
            "mvp_outcome": "A student completes a course-aware worked-example session and demonstrates the next step independently.",
            "user_stories": [
                {
                    "persona": "Engineering student",
                    "need": "Practice a difficult concept without receiving the answer immediately.",
                    "outcome": "Complete a guided solution and explain the reasoning.",
                    "priority": "must",
                }
            ],
            "in_scope": ["One course", "Guided worked examples", "Session completion measurement"],
            "out_of_scope": ["Institution administration", "Broad course marketplace"],
            "roadmap": ["Concierge prototype", "Instrumented pilot", "Retention validation"],
            "success_metrics": ["Weekly guided-session completion", "Repeat use within seven days"],
            "risks": ["Users may bypass guidance for direct answers"],
            "confidence": 74,
            "assumptions": ["One course provides enough repeated practice demand"],
            "open_questions": ["What signals actual concept mastery?"],
        }
        client = FakeStructuredClient({"ProductManagerOutput": response})
        agent = ProductManagerAgent(StructuredGenerator(client))
        context = ProductManagerContext(
            objective="Validate whether guided practice improves concept mastery.",
            primary_customer="Engineering students in gateway courses",
            value_proposition="Course-aware guided practice that builds transferable skill.",
            business_goals=["Validate repeated weekly use"],
            market_segments=["Students in gateway engineering courses: assessment pressure"],
            demand_signals=["Repeated use of worked examples"],
            market_gap="Guidance without immediately revealing answers",
            differentiation=["Measure mastery through repeated guided practice"],
            constraints=["Validate one course first"],
        )

        result = await agent.run(context)

        assert isinstance(result, ProductManagerOutput)
        assert result.user_stories[0].priority == "must"
        assert client.requests[0].context == context.model_dump(exclude_none=True)
        assert "alternatives" not in client.requests[0].context
        assert "market_sizing_hypothesis" not in client.requests[0].context

    asyncio.run(scenario())


def test_product_prompt_forbids_adjacent_specialist_work() -> None:
    normalized = PRODUCT_MANAGER_SYSTEM_PROMPT.lower()
    assert "do not design technical architecture" in normalized
    assert "do not create a go-to-market plan" in normalized
