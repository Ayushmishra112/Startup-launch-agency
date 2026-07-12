import asyncio

from app.agents.competitor_analysis.agent import CompetitorAnalysisAgent
from app.agents.competitor_analysis.prompt import COMPETITOR_ANALYSIS_SYSTEM_PROMPT
from app.agents.competitor_analysis.schemas import (
    CompetitorAnalysisContext,
    CompetitorAnalysisOutput,
)
from app.infrastructure.llm.fake import FakeStructuredClient
from app.llm.service import StructuredGenerator


def test_competitor_agent_includes_workflow_substitutes_without_market_context() -> None:
    async def scenario() -> None:
        response = {
            "landscape_summary": "The primary alternatives are generic AI answer tools, tutoring, and self-directed course materials.",
            "alternatives": [
                {
                    "name": "Generic AI answer assistants",
                    "category": "Indirect software substitute",
                    "current_workflow": "Students ask for direct solutions when stuck.",
                    "strengths": ["Fast and broadly available"],
                    "weaknesses": ["May not build transferable problem-solving skill"],
                },
                {
                    "name": "Office hours and tutoring",
                    "category": "Human-service substitute",
                    "current_workflow": "Students seek synchronous help from instructors or tutors.",
                    "strengths": ["High-context human guidance"],
                    "weaknesses": ["Limited availability and inconsistent access"],
                },
            ],
            "market_gap": "A course-aware workflow that guides practice without immediately revealing answers.",
            "differentiation": ["Measure mastery through repeated guided practice"],
            "risks": ["Generic tools may add similar tutoring modes quickly"],
            "confidence": 67,
            "assumptions": ["Students currently combine several substitutes"],
            "open_questions": ["Which alternative is used most frequently?"],
        }
        client = FakeStructuredClient({"CompetitorAnalysisOutput": response})
        agent = CompetitorAnalysisAgent(StructuredGenerator(client))
        context = CompetitorAnalysisContext(
            objective="Validate whether guided practice improves concept mastery.",
            problem_statement="Students struggle to turn explanations into repeatable skill.",
            primary_customer="Engineering students in gateway courses",
            value_proposition="Course-aware guided practice that builds transferable skill.",
            business_assumptions=["The problem recurs during the course"],
        )

        result = await agent.run(context)

        assert isinstance(result, CompetitorAnalysisOutput)
        assert len(result.alternatives) == 2
        assert client.requests[0].context == context.model_dump(exclude_none=True)
        assert "market_summary" not in client.requests[0].context
        assert "market_segments" not in client.requests[0].context

    asyncio.run(scenario())


def test_competitor_prompt_requires_substitutes_and_forbids_invented_facts() -> None:
    normalized = COMPETITOR_ANALYSIS_SYSTEM_PROMPT.lower()
    assert "workflow substitutes" in normalized
    assert "do not fabricate" in normalized
