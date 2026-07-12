import asyncio

from app.agents.market_research.agent import MarketResearchAgent
from app.agents.market_research.prompt import MARKET_RESEARCH_SYSTEM_PROMPT
from app.agents.market_research.schemas import MarketResearchContext, MarketResearchOutput
from app.infrastructure.llm.fake import FakeStructuredClient
from app.llm.service import StructuredGenerator


def test_market_research_agent_uses_bounded_context_and_labels_evidence() -> None:
    async def scenario() -> None:
        response = {
            "market_summary": "Demand should be tested first in difficult foundational engineering courses.",
            "segments": [
                {
                    "name": "Students in gateway engineering courses",
                    "pain": "Repeated difficulty applying concepts under assessment pressure.",
                    "why_now": "AI-assisted study behavior is increasing, but guided practice quality remains uncertain.",
                }
            ],
            "demand_signals": ["Repeated use of worked examples and tutoring support"],
            "market_sizing_hypothesis": "Use enrolled students in one gateway course multiplied by validated annual willingness to pay; no external figures are asserted.",
            "trends": ["Growing adoption of AI-assisted learning workflows"],
            "risks": ["Students may prefer answer generation over guided practice"],
            "confidence": 61,
            "assumptions": ["The problem recurs weekly during a course"],
            "open_questions": ["Which course has the highest urgency?"],
            "evidence_notes": ["No external research source was supplied; all claims are hypotheses."],
        }
        client = FakeStructuredClient({"MarketResearchOutput": response})
        agent = MarketResearchAgent(StructuredGenerator(client))
        context = MarketResearchContext(
            objective="Validate whether guided practice improves concept mastery.",
            problem_statement="Students struggle to turn explanations into repeatable skill.",
            target_users=["Engineering students"],
            primary_customer="Engineering students in gateway courses",
            business_assumptions=["The problem recurs during the course"],
        )

        result = await agent.run(context)

        assert isinstance(result, MarketResearchOutput)
        assert result.confidence == 61
        assert client.requests[0].context == context.model_dump(exclude_none=True)
        assert set(client.requests[0].context) == {
            "objective",
            "problem_statement",
            "target_users",
            "primary_customer",
            "business_assumptions",
        }

    asyncio.run(scenario())


def test_market_prompt_forbids_fabricated_research() -> None:
    normalized = MARKET_RESEARCH_SYSTEM_PROMPT.lower()
    assert "do not fabricate" in normalized
    assert "market sizing" in normalized
    assert "evidence" in normalized
