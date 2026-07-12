import asyncio
from datetime import datetime, timezone
from typing import Any, Awaitable, Dict, List, Tuple

from app.agents.business_analyst.agent import BusinessAnalystAgent
from app.agents.business_analyst.schemas import BusinessAnalystOutput
from app.agents.ceo.agent import CEOAgent
from app.agents.ceo.schemas import CEOInput, CEOOutput
from app.agents.competitor_analysis.agent import CompetitorAnalysisAgent
from app.agents.competitor_analysis.schemas import CompetitorAnalysisOutput
from app.agents.go_to_market.agent import GoToMarketAgent
from app.agents.go_to_market.schemas import GoToMarketOutput
from app.agents.market_research.agent import MarketResearchAgent
from app.agents.market_research.schemas import MarketResearchOutput
from app.agents.product_manager.agent import ProductManagerAgent
from app.agents.product_manager.schemas import ProductManagerOutput
from app.agents.reviewer.agent import ReviewerAgent
from app.agents.reviewer.schemas import ReviewerOutput, RevisionRequest
from app.agents.technical_architect.agent import TechnicalArchitectAgent
from app.agents.technical_architect.schemas import TechnicalArchitectOutput
from app.application.orchestration.context_builder import AgentContextBuilder
from app.application.orchestration.fake_runner import FakeEngagementRunner
from app.application.orchestration.revision_policy import RevisionPolicy
from app.domain.engagement import AgentArtifact
from app.domain.enums import AgentStatus, ReportSectionStatus
from app.domain.events import EventType, ReportSectionPayload
from app.domain.ports import EngagementRepository, EventBroker


class AgentEngagementRunner(FakeEngagementRunner):
    def __init__(
        self,
        repository: EngagementRepository,
        broker: EventBroker,
        ceo: CEOAgent,
        business_analyst: BusinessAnalystAgent,
        market_research: MarketResearchAgent,
        competitor_analysis: CompetitorAnalysisAgent,
        product_manager: ProductManagerAgent,
        technical_architect: TechnicalArchitectAgent,
        go_to_market: GoToMarketAgent,
        reviewer: ReviewerAgent,
        revision_policy: RevisionPolicy,
        context_builder: AgentContextBuilder,
        step_delay: float = 0.65,
    ) -> None:
        super().__init__(repository, broker, step_delay)
        self._ceo = ceo
        self._business_analyst = business_analyst
        self._market_research = market_research
        self._competitor_analysis = competitor_analysis
        self._product_manager = product_manager
        self._technical_architect = technical_architect
        self._go_to_market = go_to_market
        self._reviewer = reviewer
        self._revision_policy = revision_policy
        self._context_builder = context_builder

    async def run(self, engagement_id: str) -> None:
        engagement = await self._require(engagement_id)
        await self._update_engagement(engagement_id, "CEO briefing")

        brief = await self._ceo.run(CEOInput(startup_idea=engagement.idea))
        brief_artifact = await self._append_artifact(
            engagement_id,
            "ceo",
            "project-brief",
            brief.model_dump(),
            [],
        )
        await self._update_engagement(
            engagement_id, "Business framing", brief.engagement_title
        )
        assignment = next(
            item for item in brief.assignments if item.agent_key == "business-analyst"
        )
        await self._message(
            engagement_id,
            "ceo",
            "assignment",
            "Business Analyst, {}".format(assignment.objective),
            "Assignment · Business thesis",
        )
        await self._status(
            engagement_id,
            "ceo",
            AgentStatus.WORKING,
            "Monitoring specialist work",
            brief.confidence,
        )
        await self._status(
            engagement_id,
            "business-analyst",
            AgentStatus.WORKING,
            assignment.objective,
            None,
        )
        await self._pause()

        business = await self._business_analyst.run(
            self._context_builder.for_business_analyst(brief)
        )
        business_artifact = await self._deliver(
            engagement_id=engagement_id,
            agent_id="business-analyst",
            artifact_type="business-analysis",
            payload=business.model_dump(),
            source_artifact_ids=[brief_artifact.id],
            section_id="business",
            summary=business.value_proposition,
            highlights=[
                business.problem_statement,
                business.primary_customer,
                business.business_goals[0],
            ],
            confidence=business.confidence,
            message="{} {}".format(
                business.problem_statement, business.value_proposition
            ),
            reference="Finding · Business thesis",
            completion_task="Business thesis delivered",
        )

        await self._update_engagement(engagement_id, "Market validation")
        await self._status(
            engagement_id,
            "market-research",
            AgentStatus.WORKING,
            "Testing demand and segment assumptions",
            None,
        )
        await self._status(
            engagement_id,
            "competitor-analysis",
            AgentStatus.WORKING,
            "Mapping alternatives and differentiation",
            None,
        )
        market, competition = await self._run_parallel(
            self._market_research.run(
                self._context_builder.for_market_research(brief, business)
            ),
            self._competitor_analysis.run(
                self._context_builder.for_competitor_analysis(brief, business)
            ),
        )
        market_artifact = await self._deliver_market(
            engagement_id, market, brief_artifact.id, business_artifact.id
        )
        competition_artifact = await self._deliver_competition(
            engagement_id, competition, brief_artifact.id, business_artifact.id
        )

        await self._update_engagement(engagement_id, "Product definition")
        await self._status(
            engagement_id,
            "product-manager",
            AgentStatus.WORKING,
            "Reducing findings to a testable MVP",
            None,
        )
        product = await self._product_manager.run(
            self._context_builder.for_product_manager(
                brief, business, market, competition
            )
        )
        product_artifact = await self._deliver(
            engagement_id=engagement_id,
            agent_id="product-manager",
            artifact_type="product-strategy",
            payload=product.model_dump(),
            source_artifact_ids=[
                brief_artifact.id,
                business_artifact.id,
                market_artifact.id,
                competition_artifact.id,
            ],
            section_id="product",
            summary=product.product_thesis,
            highlights=[product.mvp_outcome, *product.in_scope[:2]],
            confidence=product.confidence,
            message="{} {}".format(product.product_thesis, product.mvp_outcome),
            reference="Decision · Product strategy",
            completion_task="Product strategy delivered",
        )

        await self._update_engagement(engagement_id, "Launch planning")
        await self._status(
            engagement_id,
            "technical-architect",
            AgentStatus.WORKING,
            "Designing the approved MVP architecture",
            None,
        )
        await self._status(
            engagement_id,
            "go-to-market",
            AgentStatus.WORKING,
            "Designing validation and launch experiments",
            None,
        )
        architecture, gtm = await self._run_parallel(
            self._technical_architect.run(
                self._context_builder.for_technical_architect(brief, product)
            ),
            self._go_to_market.run(
                self._context_builder.for_go_to_market(
                    brief, business, market, competition, product
                )
            ),
        )
        architecture_artifact = await self._deliver_architecture(
            engagement_id, architecture, brief_artifact.id, product_artifact.id
        )
        gtm_artifact = await self._deliver_gtm(
            engagement_id,
            gtm,
            [
                brief_artifact.id,
                business_artifact.id,
                market_artifact.id,
                competition_artifact.id,
                product_artifact.id,
            ],
        )

        await self._run_review_cycle(
            engagement_id=engagement_id,
            brief=brief,
            outputs={
                "business-analyst": business,
                "market-research": market,
                "competitor-analysis": competition,
                "product-manager": product,
                "technical-architect": architecture,
                "go-to-market": gtm,
            },
            artifacts={
                "business-analyst": business_artifact,
                "market-research": market_artifact,
                "competitor-analysis": competition_artifact,
                "product-manager": product_artifact,
                "technical-architect": architecture_artifact,
                "go-to-market": gtm_artifact,
            },
            project_brief_artifact=brief_artifact,
        )

    async def _run_review_cycle(
        self,
        engagement_id: str,
        brief: CEOOutput,
        outputs: Dict[str, Any],
        artifacts: Dict[str, AgentArtifact],
        project_brief_artifact: AgentArtifact,
    ) -> None:
        await self._update_engagement(engagement_id, "Independent review")
        await self._status(
            engagement_id,
            "reviewer",
            AgentStatus.WORKING,
            "Checking contradictions, evidence, and risk",
            None,
        )
        specialist_artifacts = [project_brief_artifact, *artifacts.values()]
        initial_review = await self._reviewer.run(
            self._context_builder.for_reviewer(specialist_artifacts, review_round=1)
        )
        self._revision_policy.validate(
            initial_review,
            {artifact.id: artifact.agent_id for artifact in specialist_artifacts},
            review_round=1,
        )
        initial_review_artifact = await self._append_artifact(
            engagement_id,
            "reviewer",
            "review",
            initial_review.model_dump(),
            [artifact.id for artifact in specialist_artifacts],
            1,
        )
        if initial_review.status == "revision_required":
            await self._message(
                engagement_id,
                "reviewer",
                "challenge",
                initial_review.executive_assessment,
                "Challenge · Independent review",
            )
        else:
            await self._message(
                engagement_id,
                "reviewer",
                "finding",
                initial_review.executive_assessment,
                "Finding · Independent review",
            )

        selected = self._revision_policy.select(initial_review, review_round=1)
        for request in selected:
            await self._apply_revision(
                engagement_id,
                request,
                initial_review_artifact,
                brief,
                outputs,
                artifacts,
                project_brief_artifact,
            )

        if selected:
            latest_specialists = [project_brief_artifact, *artifacts.values()]
            final_review = await self._reviewer.run(
                self._context_builder.for_reviewer(
                    latest_specialists, review_round=2
                )
            )
            self._revision_policy.validate(
                final_review,
                {artifact.id: artifact.agent_id for artifact in latest_specialists},
                review_round=2,
            )
            final_review_artifact = await self._append_artifact(
                engagement_id,
                "reviewer",
                "review",
                final_review.model_dump(),
                [
                    *[artifact.id for artifact in latest_specialists],
                    initial_review_artifact.id,
                ],
                2,
            )
            await self._message(
                engagement_id,
                "reviewer",
                "finding",
                final_review.executive_assessment,
                "Finding · Final review",
            )
        else:
            final_review = initial_review
            final_review_artifact = initial_review_artifact

        await self._project_report(
            engagement_id,
            "review",
            final_review.executive_assessment,
            final_review.unresolved_risks
            or ["No blocking contradiction remains."],
            final_review.confidence,
        )
        await self._status(
            engagement_id,
            "reviewer",
            AgentStatus.COMPLETED,
            "Final review delivered",
            final_review.confidence,
        )

        latest_specialists = [project_brief_artifact, *artifacts.values()]
        await self._update_engagement(
            engagement_id, "Executive synthesis", brief.engagement_title
        )
        synthesis = await self._ceo.synthesize(
            self._context_builder.for_ceo_synthesis(
                latest_specialists, final_review_artifact, final_review
            )
        )
        allowed_source_ids = {
            artifact.id for artifact in latest_specialists
        } | {final_review_artifact.id}
        requested_source_ids = set(synthesis.source_artifact_ids)
        for action in synthesis.next_30_day_plan:
            requested_source_ids.update(action.source_artifact_ids)
        if not requested_source_ids.issubset(allowed_source_ids):
            raise ValueError("CEO synthesis referenced an unknown artifact")

        recommendation_artifact = await self._append_artifact(
            engagement_id,
            "ceo",
            "ceo-recommendation",
            synthesis.model_dump(),
            [artifact.id for artifact in latest_specialists]
            + [final_review_artifact.id],
            1,
        )
        await self._project_report(
            engagement_id,
            "review",
            synthesis.recommendation,
            [
                "Decision: {}".format(
                    synthesis.launch_decision.replace("_", " ").title()
                ),
                *synthesis.key_decisions,
                "30-day action: {}".format(synthesis.next_30_day_plan[0].action),
                *[
                    "Risk: {}".format(risk)
                    for risk in synthesis.unresolved_risks
                ],
            ],
            synthesis.confidence,
        )
        await self._message(
            engagement_id,
            "ceo",
            "decision",
            synthesis.recommendation,
            "Decision · {}".format(recommendation_artifact.id),
        )
        await self._status(
            engagement_id,
            "ceo",
            AgentStatus.COMPLETED,
            "Final recommendation delivered",
            synthesis.confidence,
        )
        await self._complete(engagement_id, brief.engagement_title)

    async def _apply_revision(
        self,
        engagement_id: str,
        request: RevisionRequest,
        review_artifact: AgentArtifact,
        brief: CEOOutput,
        outputs: Dict[str, Any],
        artifacts: Dict[str, AgentArtifact],
        project_brief_artifact: AgentArtifact,
    ) -> None:
        original = artifacts[request.target_agent]
        if request.target_artifact_id != original.id:
            raise ValueError("Revision request targeted a stale or unknown artifact")

        await self._status(
            engagement_id,
            request.target_agent,
            AgentStatus.WORKING,
            "Applying reviewer revision",
            None,
        )
        target = request.target_agent
        if target == "business-analyst":
            output = await self._business_analyst.run(
                self._context_builder.for_business_analyst(
                    brief, request.instruction
                )
            )
            projection = (
                "business-analysis",
                "business",
                output.value_proposition,
                [output.problem_statement, output.primary_customer, output.business_goals[0]],
                "{} {}".format(output.problem_statement, output.value_proposition),
            )
        elif target == "market-research":
            output = await self._market_research.run(
                self._context_builder.for_market_research(
                    brief, outputs["business-analyst"], request.instruction
                )
            )
            projection = (
                "market-research",
                "market",
                output.market_summary,
                [output.segments[0].name, output.demand_signals[0], output.market_sizing_hypothesis],
                output.market_summary,
            )
        elif target == "competitor-analysis":
            output = await self._competitor_analysis.run(
                self._context_builder.for_competitor_analysis(
                    brief, outputs["business-analyst"], request.instruction
                )
            )
            projection = (
                "competitor-analysis",
                "competition",
                output.landscape_summary,
                [output.market_gap, *output.differentiation[:2]],
                "{} {}".format(output.landscape_summary, output.market_gap),
            )
        elif target == "product-manager":
            output = await self._product_manager.run(
                self._context_builder.for_product_manager(
                    brief,
                    outputs["business-analyst"],
                    outputs["market-research"],
                    outputs["competitor-analysis"],
                    request.instruction,
                )
            )
            projection = (
                "product-strategy",
                "product",
                output.product_thesis,
                [output.mvp_outcome, *output.in_scope[:2]],
                "{} {}".format(output.product_thesis, output.mvp_outcome),
            )
        elif target == "technical-architect":
            output = await self._technical_architect.run(
                self._context_builder.for_technical_architect(
                    brief, outputs["product-manager"], request.instruction
                )
            )
            projection = (
                "technical-architecture",
                "technical",
                output.architecture_summary,
                [output.components[0].name, output.model_strategy],
                output.architecture_summary,
            )
        else:
            output = await self._go_to_market.run(
                self._context_builder.for_go_to_market(
                    brief,
                    outputs["business-analyst"],
                    outputs["market-research"],
                    outputs["competitor-analysis"],
                    outputs["product-manager"],
                    request.instruction,
                )
            )
            projection = (
                "go-to-market",
                "gtm",
                output.positioning,
                [output.ideal_customer_profile, output.channels[0], output.experiments[0].metric],
                "{} {}".format(output.positioning, output.experiments[0].hypothesis),
            )

        artifact_type, section_id, summary, highlights, message = projection
        context_artifacts = self._revision_context_artifacts(
            target, project_brief_artifact, artifacts
        )
        revised = await self._deliver(
            engagement_id=engagement_id,
            agent_id=target,
            artifact_type=artifact_type,
            payload=output.model_dump(),
            source_artifact_ids=[
                *[artifact.id for artifact in context_artifacts],
                original.id,
                review_artifact.id,
            ],
            section_id=section_id,
            summary=summary,
            highlights=highlights,
            confidence=output.confidence,
            message=message,
            reference="Revision · {}".format(request.id),
            completion_task="Targeted revision delivered",
            message_kind="revision",
            version=original.version + 1,
        )
        outputs[target] = output
        artifacts[target] = revised

    @staticmethod
    def _revision_context_artifacts(
        target: str,
        project_brief: AgentArtifact,
        artifacts: Dict[str, AgentArtifact],
    ) -> List[AgentArtifact]:
        dependencies = {
            "business-analyst": [],
            "market-research": ["business-analyst"],
            "competitor-analysis": ["business-analyst"],
            "product-manager": [
                "business-analyst",
                "market-research",
                "competitor-analysis",
            ],
            "technical-architect": ["product-manager"],
            "go-to-market": [
                "business-analyst",
                "market-research",
                "competitor-analysis",
                "product-manager",
            ],
        }
        return [project_brief, *[artifacts[key] for key in dependencies[target]]]

    async def _run_parallel(self, *operations: Awaitable[Any]) -> Tuple[Any, ...]:
        tasks = [asyncio.ensure_future(operation) for operation in operations]
        try:
            return tuple(await asyncio.gather(*tasks))
        except BaseException:
            for task in tasks:
                if not task.done():
                    task.cancel()
            await asyncio.gather(*tasks, return_exceptions=True)
            raise

    async def _deliver_market(
        self,
        engagement_id: str,
        output: MarketResearchOutput,
        brief_artifact_id: str,
        business_artifact_id: str,
    ) -> AgentArtifact:
        return await self._deliver(
            engagement_id=engagement_id,
            agent_id="market-research",
            artifact_type="market-research",
            payload=output.model_dump(),
            source_artifact_ids=[brief_artifact_id, business_artifact_id],
            section_id="market",
            summary=output.market_summary,
            highlights=[
                output.segments[0].name,
                output.demand_signals[0],
                output.market_sizing_hypothesis,
            ],
            confidence=output.confidence,
            message=output.market_summary,
            reference="Finding · Market research",
            completion_task="Market research delivered",
        )

    async def _deliver_competition(
        self,
        engagement_id: str,
        output: CompetitorAnalysisOutput,
        brief_artifact_id: str,
        business_artifact_id: str,
    ) -> AgentArtifact:
        return await self._deliver(
            engagement_id=engagement_id,
            agent_id="competitor-analysis",
            artifact_type="competitor-analysis",
            payload=output.model_dump(),
            source_artifact_ids=[brief_artifact_id, business_artifact_id],
            section_id="competition",
            summary=output.landscape_summary,
            highlights=[output.market_gap, *output.differentiation[:2]],
            confidence=output.confidence,
            message="{} {}".format(output.landscape_summary, output.market_gap),
            reference="Finding · Competitive landscape",
            completion_task="Competitive analysis delivered",
        )

    async def _deliver_architecture(
        self,
        engagement_id: str,
        output: TechnicalArchitectOutput,
        brief_artifact_id: str,
        product_artifact_id: str,
    ) -> AgentArtifact:
        return await self._deliver(
            engagement_id=engagement_id,
            agent_id="technical-architect",
            artifact_type="technical-architecture",
            payload=output.model_dump(),
            source_artifact_ids=[brief_artifact_id, product_artifact_id],
            section_id="technical",
            summary=output.architecture_summary,
            highlights=[output.components[0].name, output.model_strategy],
            confidence=output.confidence,
            message=output.architecture_summary,
            reference="Finding · Technical architecture",
            completion_task="Technical architecture delivered",
        )

    async def _deliver_gtm(
        self,
        engagement_id: str,
        output: GoToMarketOutput,
        source_artifact_ids: List[str],
    ) -> AgentArtifact:
        return await self._deliver(
            engagement_id=engagement_id,
            agent_id="go-to-market",
            artifact_type="go-to-market",
            payload=output.model_dump(),
            source_artifact_ids=source_artifact_ids,
            section_id="gtm",
            summary=output.positioning,
            highlights=[
                output.ideal_customer_profile,
                output.channels[0],
                output.experiments[0].metric,
            ],
            confidence=output.confidence,
            message="{} {}".format(
                output.positioning, output.experiments[0].hypothesis
            ),
            reference="Decision · Go-to-market",
            completion_task="Go-to-market strategy delivered",
        )

    async def _deliver(
        self,
        engagement_id: str,
        agent_id: str,
        artifact_type: str,
        payload: Dict[str, Any],
        source_artifact_ids: List[str],
        section_id: str,
        summary: str,
        highlights: List[str],
        confidence: int,
        message: str,
        reference: str,
        completion_task: str,
        message_kind: str = "finding",
        version: int = 1,
    ) -> AgentArtifact:
        artifact = await self._append_artifact(
            engagement_id,
            agent_id,
            artifact_type,
            payload,
            source_artifact_ids,
            version,
        )
        await self._message(
            engagement_id, agent_id, message_kind, message, reference
        )
        await self._project_report(
            engagement_id, section_id, summary, highlights, confidence
        )
        await self._status(
            engagement_id,
            agent_id,
            AgentStatus.COMPLETED,
            completion_task,
            confidence,
        )
        await self._pause()
        return artifact

    async def _append_artifact(
        self,
        engagement_id: str,
        agent_id: str,
        artifact_type: str,
        payload: Dict[str, Any],
        source_artifact_ids: List[str],
        version: int = 1,
    ) -> AgentArtifact:
        engagement = await self._require(engagement_id)
        artifact = AgentArtifact(
            id="artifact-{:02d}".format(len(engagement.artifacts) + 1),
            agent_id=agent_id,
            artifact_type=artifact_type,
            version=version,
            created_at=datetime.now(timezone.utc),
            source_artifact_ids=source_artifact_ids,
            payload=payload,
        )
        engagement.artifacts.append(artifact)
        engagement.updated_at = artifact.created_at
        await self._repository.save(engagement)
        return artifact

    async def _project_report(
        self,
        engagement_id: str,
        section_id: str,
        summary: str,
        highlights: List[str],
        confidence: int,
    ) -> None:
        engagement = await self._require(engagement_id)
        section = next(
            item for item in engagement.report_sections if item.id == section_id
        )
        section.status = ReportSectionStatus.READY
        section.summary = summary
        section.highlights = highlights
        section.confidence = confidence
        section.updated_at = datetime.now(timezone.utc)
        engagement.completed_sections = sum(
            item.status == ReportSectionStatus.READY
            for item in engagement.report_sections
        )
        await self._publish_and_save(
            engagement,
            EventType.REPORT_SECTION_UPDATED,
            ReportSectionPayload(
                section=section,
                completed_sections=engagement.completed_sections,
            ),
        )
