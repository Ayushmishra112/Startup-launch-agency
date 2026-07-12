import asyncio

from app.agents.business_analyst.agent import BusinessAnalystAgent
from app.agents.ceo.agent import CEOAgent
from app.agents.competitor_analysis.agent import CompetitorAnalysisAgent
from app.agents.go_to_market.agent import GoToMarketAgent
from app.agents.market_research.agent import MarketResearchAgent
from app.agents.product_manager.agent import ProductManagerAgent
from app.agents.reviewer.agent import ReviewerAgent
from app.agents.technical_architect.agent import TechnicalArchitectAgent
from app.application.engagement_service import EngagementService
from app.application.orchestration.agent_runner import AgentEngagementRunner
from app.application.orchestration.context_builder import AgentContextBuilder
from app.application.orchestration.revision_policy import RevisionPolicy
from app.domain.engagement import EngagementSnapshot
from app.domain.enums import EngagementStatus
from app.infrastructure.events.in_memory import InMemoryEventBroker
from app.infrastructure.llm.fake import FakeStructuredClient
from app.infrastructure.llm.fake_responses import DEFAULT_FAKE_RESPONSES
from app.infrastructure.repositories.memory import InMemoryEngagementRepository
from app.llm.errors import ProviderError
from app.llm.service import StructuredGenerator


def approved_review(_request):
    return {
        "status": "approved",
        "executive_assessment": "No blocking contradiction remains in the specialist artifacts.",
        "findings": [],
        "revision_requests": [],
        "unresolved_risks": ["Willingness to pay remains unvalidated"],
        "confidence": 85,
        "assumptions": [],
        "open_questions": [],
    }


class ConcurrencyTrackingClient(FakeStructuredClient):
    def __init__(self):
        responses = dict(DEFAULT_FAKE_RESPONSES)
        responses["ReviewerOutput"] = approved_review
        super().__init__(responses)
        self.active = 0
        self.max_active = 0

    async def generate(self, request):
        parallel_schema_names = {
            "MarketResearchOutput",
            "CompetitorAnalysisOutput",
            "TechnicalArchitectOutput",
            "GoToMarketOutput",
        }
        if request.schema_name not in parallel_schema_names:
            return await super().generate(request)
        self.active += 1
        self.max_active = max(self.max_active, self.active)
        try:
            await asyncio.sleep(0.01)
            return await super().generate(request)
        finally:
            self.active -= 1


class FailingBranchClient(FakeStructuredClient):
    def __init__(self):
        super().__init__(DEFAULT_FAKE_RESPONSES)
        self.competitor_cancelled = False

    async def generate(self, request):
        if request.schema_name == "MarketResearchOutput":
            await asyncio.sleep(0)
            raise ProviderError("market provider failed")
        if request.schema_name == "CompetitorAnalysisOutput":
            try:
                await asyncio.sleep(10)
            except asyncio.CancelledError:
                self.competitor_cancelled = True
                raise
        return await super().generate(request)


def test_specialist_graph_preserves_dependencies_and_runs_independent_branches_in_parallel() -> None:
    async def scenario() -> None:
        repository = InMemoryEngagementRepository()
        broker = InMemoryEventBroker()
        client = ConcurrencyTrackingClient()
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
        await repository.add(
            EngagementSnapshot.create(
                "eng-graph",
                "An AI tutor for engineering students that uses guided practice.",
            )
        )

        await runner.run("eng-graph")

        completed = await repository.get("eng-graph")
        assert completed is not None
        assert completed.status == EngagementStatus.COMPLETED
        assert client.max_active == 2
        specialist_types = {
            "project-brief",
            "business-analysis",
            "market-research",
            "competitor-analysis",
            "product-strategy",
            "technical-architecture",
            "go-to-market",
        }
        artifacts = {
            artifact.artifact_type: artifact
            for artifact in completed.artifacts
            if artifact.artifact_type in specialist_types
        }
        assert set(artifacts) == specialist_types
        assert artifacts["market-research"].source_artifact_ids == [
            artifacts["project-brief"].id,
            artifacts["business-analysis"].id
        ]
        assert artifacts["competitor-analysis"].source_artifact_ids == [
            artifacts["project-brief"].id,
            artifacts["business-analysis"].id
        ]
        assert artifacts["product-strategy"].source_artifact_ids == [
            artifacts["project-brief"].id,
            artifacts["business-analysis"].id,
            artifacts["market-research"].id,
            artifacts["competitor-analysis"].id,
        ]
        assert artifacts["technical-architecture"].source_artifact_ids == [
            artifacts["project-brief"].id,
            artifacts["product-strategy"].id
        ]
        assert artifacts["go-to-market"].source_artifact_ids == [
            artifacts["project-brief"].id,
            artifacts["business-analysis"].id,
            artifacts["market-research"].id,
            artifacts["competitor-analysis"].id,
            artifacts["product-strategy"].id,
        ]
        schema_order = [request.schema_name for request in client.requests]
        assert schema_order[:2] == ["CEOOutput", "BusinessAnalystOutput"]
        assert set(schema_order[2:4]) == {
            "MarketResearchOutput",
            "CompetitorAnalysisOutput",
        }
        assert schema_order[4] == "ProductManagerOutput"
        assert set(schema_order[5:7]) == {
            "TechnicalArchitectOutput",
            "GoToMarketOutput",
        }

    asyncio.run(scenario())


def test_parallel_branch_failure_cancels_sibling_and_fails_without_partial_artifacts() -> None:
    async def scenario() -> None:
        repository = InMemoryEngagementRepository()
        broker = InMemoryEventBroker()
        client = FailingBranchClient()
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
        service = EngagementService(repository, broker, runner)
        engagement = await service.create(
            "An AI tutor for engineering students that uses guided practice."
        )

        await service.run(engagement.id)

        failed = await repository.get(engagement.id)
        assert failed is not None
        assert failed.status == EngagementStatus.FAILED
        assert client.competitor_cancelled is True
        assert [artifact.artifact_type for artifact in failed.artifacts] == [
            "project-brief",
            "business-analysis",
        ]

    asyncio.run(scenario())
