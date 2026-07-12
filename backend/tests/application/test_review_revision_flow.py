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
from app.infrastructure.llm.fake_responses import (
    DEFAULT_FAKE_RESPONSES,
    fake_product_manager,
)
from app.infrastructure.repositories.memory import InMemoryEngagementRepository
from app.llm.service import StructuredGenerator


def reviewer_response(request):
    if request.context["review_round"] == 1:
        return {
            "status": "revision_required",
            "executive_assessment": "Product strategy needs one explicit repeat-use validation checkpoint.",
            "findings": [
                {
                    "id": "finding-repeat-use",
                    "severity": "major",
                    "category": "evidence_gap",
                    "description": "Repeat use is assumed but not represented as an MVP checkpoint.",
                    "artifact_ids": ["artifact-02", "artifact-05"],
                }
            ],
            "revision_requests": [
                {
                    "id": "revision-business",
                    "target_agent": "business-analyst",
                    "target_artifact_id": "artifact-02",
                    "instruction": "Clarify that repeat use remains an explicit business assumption.",
                    "severity": "minor",
                },
                {
                    "id": "revision-product",
                    "target_agent": "product-manager",
                    "target_artifact_id": "artifact-05",
                    "instruction": "Add a repeat-use validation checkpoint to the MVP strategy.",
                    "severity": "major",
                }
            ],
            "unresolved_risks": ["Repeat use is unvalidated"],
            "confidence": 82,
            "assumptions": [],
            "open_questions": [],
        }
    return {
        "status": "approved",
        "executive_assessment": "The targeted product revision closes the material evidence gap.",
        "findings": [],
        "revision_requests": [],
        "unresolved_risks": ["Willingness to pay remains unvalidated"],
        "confidence": 88,
        "assumptions": [],
        "open_questions": [],
    }


def revised_product(request):
    output = dict(fake_product_manager(request))
    if request.context.get("revision_instruction"):
        output["product_thesis"] = (
            "The revised MVP validates one repeated outcome through an explicit seven-day checkpoint."
        )
        output["in_scope"] = [
            "One end-to-end core workflow",
            "Seven-day repeat-use checkpoint",
        ]
        output["confidence"] = 79
    return output


def ceo_final_response(request):
    return {
        "launch_decision": "proceed_with_conditions",
        "recommendation": "Run a narrow validation pilot and require repeat use before expanding scope.",
        "key_decisions": ["Start narrow", "Gate expansion on seven-day repeat use"],
        "unresolved_risks": ["Willingness to pay remains unvalidated"],
        "next_30_day_plan": [
            {
                "week": 1,
                "action": "Recruit a focused validation cohort for the core workflow.",
                "success_signal": "Qualified users begin the instrumented core workflow.",
                "source_artifact_ids": ["artifact-10", "artifact-11"],
            }
        ],
        "confidence": 86,
        "source_artifact_ids": ["artifact-10", "artifact-11"],
        "assumptions": ["The revised product artifact is implemented faithfully"],
        "open_questions": [],
    }


def test_review_revision_rereview_and_ceo_synthesis_are_bounded_and_provenanced() -> None:
    async def scenario() -> None:
        responses = dict(DEFAULT_FAKE_RESPONSES)
        responses.update(
            {
                "ProductManagerOutput": revised_product,
                "ReviewerOutput": reviewer_response,
                "CEOFinalOutput": ceo_final_response,
            }
        )
        client = FakeStructuredClient(responses)
        generator = StructuredGenerator(client)
        repository = InMemoryEngagementRepository()
        broker = InMemoryEventBroker()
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
                "eng-review",
                "An AI tutor for engineering students that uses guided practice.",
            )
        )

        await runner.run("eng-review")

        completed = await repository.get("eng-review")
        assert completed is not None
        assert completed.status == EngagementStatus.COMPLETED
        product_artifacts = [
            artifact
            for artifact in completed.artifacts
            if artifact.artifact_type == "product-strategy"
        ]
        business_artifacts = [
            artifact
            for artifact in completed.artifacts
            if artifact.artifact_type == "business-analysis"
        ]
        review_artifacts = [
            artifact for artifact in completed.artifacts if artifact.artifact_type == "review"
        ]
        recommendation = next(
            artifact
            for artifact in completed.artifacts
            if artifact.artifact_type == "ceo-recommendation"
        )
        assert [artifact.version for artifact in product_artifacts] == [1, 2]
        assert product_artifacts[1].source_artifact_ids[-2:] == [
            product_artifacts[0].id,
            review_artifacts[0].id,
        ]
        assert business_artifacts[1].id in product_artifacts[1].source_artifact_ids
        assert [artifact.version for artifact in review_artifacts] == [1, 2]
        assert recommendation.source_artifact_ids[-1] == review_artifacts[1].id
        schema_names = [request.schema_name for request in client.requests]
        assert schema_names.count("ProductManagerOutput") == 2
        assert schema_names.count("ReviewerOutput") == 2
        assert schema_names.count("CEOFinalOutput") == 1
        assert any(message.kind == "challenge" for message in completed.messages)
        assert any(message.kind == "revision" for message in completed.messages)
        assert completed.report_sections[-1].summary == (
            "Run a narrow validation pilot and require repeat use before expanding scope."
        )
        assert "Decision: Proceed With Conditions" in completed.report_sections[-1].highlights

    asyncio.run(scenario())
