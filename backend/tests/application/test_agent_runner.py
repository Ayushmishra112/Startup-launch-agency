import asyncio

from app.agents.business_analyst.agent import BusinessAnalystAgent
from app.agents.ceo.agent import CEOAgent
from app.agents.competitor_analysis.agent import CompetitorAnalysisAgent
from app.agents.go_to_market.agent import GoToMarketAgent
from app.agents.market_research.agent import MarketResearchAgent
from app.agents.product_manager.agent import ProductManagerAgent
from app.agents.reviewer.agent import ReviewerAgent
from app.agents.technical_architect.agent import TechnicalArchitectAgent
from app.application.orchestration.agent_runner import AgentEngagementRunner
from app.application.orchestration.context_builder import AgentContextBuilder
from app.application.orchestration.revision_policy import RevisionPolicy
from app.domain.engagement import EngagementSnapshot
from app.domain.enums import EngagementStatus
from app.infrastructure.events.in_memory import InMemoryEventBroker
from app.infrastructure.llm.fake import FakeStructuredClient
from app.infrastructure.llm.fake_responses import DEFAULT_FAKE_RESPONSES
from app.infrastructure.repositories.memory import InMemoryEngagementRepository
from app.llm.service import StructuredGenerator


def test_hybrid_runner_uses_ceo_then_allow_listed_business_analyst_context() -> None:
    async def scenario() -> None:
        repository = InMemoryEngagementRepository()
        broker = InMemoryEventBroker()
        responses = dict(DEFAULT_FAKE_RESPONSES)
        responses.update(
            {
                "CEOOutput": {
                    "engagement_title": "Engineering Mastery Tutor",
                    "objective": "Validate whether guided practice improves concept mastery.",
                    "problem_hypothesis": "Students struggle to convert explanations into skill.",
                    "target_users": ["Engineering students"],
                    "constraints": ["Validate one course first"],
                    "success_definition": ["Students return for guided practice"],
                    "assignments": [
                        {
                            "agent_key": "business-analyst",
                            "objective": "Define customer, value exchange, assumptions, and goals.",
                            "required_context_fields": [
                                "objective",
                                "problem_hypothesis",
                                "target_users",
                                "constraints",
                                "success_definition",
                            ],
                        }
                    ],
                    "confidence": 81,
                    "open_questions": ["Who pays first?"],
                },
                "BusinessAnalystOutput": {
                    "problem_statement": "Engineering students struggle to turn explanations into repeatable problem-solving skill.",
                    "primary_customer": "Engineering students in difficult foundational courses.",
                    "user_and_buyer_distinction": "Students are users; departments are a possible expansion buyer.",
                    "value_proposition": "Course-aware guided practice that builds transferable skill.",
                    "business_assumptions": ["Students experience this problem repeatedly."],
                    "business_goals": ["Validate repeated weekly use in one course."],
                    "confidence": 86,
                    "open_questions": ["Which course has the strongest urgency?"],
                },
            }
        )
        client = FakeStructuredClient(responses)
        generator = StructuredGenerator(client)
        runner = AgentEngagementRunner(
            repository=repository,
            broker=broker,
            ceo=CEOAgent(generator),
            business_analyst=BusinessAnalystAgent(generator),
            market_research=MarketResearchAgent(generator),
            competitor_analysis=CompetitorAnalysisAgent(generator),
            product_manager=ProductManagerAgent(generator),
            technical_architect=TechnicalArchitectAgent(generator),
            go_to_market=GoToMarketAgent(generator),
            reviewer=ReviewerAgent(generator),
            revision_policy=RevisionPolicy(),
            context_builder=AgentContextBuilder(),
            step_delay=0,
        )
        engagement = EngagementSnapshot.create(
            "eng-test",
            "An AI tutor for engineering students that uses guided practice.",
        )
        await repository.add(engagement)

        await runner.run("eng-test")

        completed = await repository.get("eng-test")
        assert completed is not None
        assert completed.status == EngagementStatus.COMPLETED
        assert completed.client == "Engineering Mastery Tutor"
        assert [artifact.artifact_type for artifact in completed.artifacts[:2]] == [
            "project-brief",
            "business-analysis",
        ]
        assert completed.artifacts[1].source_artifact_ids == [completed.artifacts[0].id]
        business = next(section for section in completed.report_sections if section.id == "business")
        assert business.confidence == 86
        assert business.summary == "Course-aware guided practice that builds transferable skill."
        assert len(client.requests) == 11
        assert set(client.requests[1].context) == {
            "objective",
            "problem_hypothesis",
            "target_users",
            "constraints",
            "success_definition",
        }

    asyncio.run(scenario())
