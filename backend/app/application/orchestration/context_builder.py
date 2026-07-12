from typing import Dict, List, Literal, Optional

from app.agents.business_analyst.schemas import (
    BusinessAnalystContext,
    BusinessAnalystOutput,
)
from app.agents.ceo.schemas import CEOFinalArtifactContext, CEOFinalContext, CEOOutput
from app.agents.competitor_analysis.schemas import (
    CompetitorAnalysisContext,
    CompetitorAnalysisOutput,
)
from app.agents.go_to_market.schemas import GoToMarketContext
from app.agents.market_research.schemas import (
    MarketResearchContext,
    MarketResearchOutput,
)
from app.agents.product_manager.schemas import ProductManagerContext, ProductManagerOutput
from app.agents.technical_architect.schemas import TechnicalArchitectContext
from app.agents.reviewer.schemas import (
    ReviewArtifactContext,
    ReviewerContext,
    ReviewerOutput,
)
from app.domain.engagement import AgentArtifact


class AgentContextBuilder:
    def for_business_analyst(
        self, brief: CEOOutput, revision_instruction: Optional[str] = None
    ) -> BusinessAnalystContext:
        return BusinessAnalystContext(
            objective=brief.objective,
            problem_hypothesis=brief.problem_hypothesis,
            target_users=brief.target_users,
            constraints=brief.constraints,
            success_definition=brief.success_definition,
            revision_instruction=revision_instruction,
        )

    def for_market_research(
        self,
        brief: CEOOutput,
        business: BusinessAnalystOutput,
        revision_instruction: Optional[str] = None,
    ) -> MarketResearchContext:
        return MarketResearchContext(
            objective=brief.objective,
            problem_statement=business.problem_statement,
            target_users=brief.target_users,
            primary_customer=business.primary_customer,
            business_assumptions=business.business_assumptions,
            revision_instruction=revision_instruction,
        )

    def for_competitor_analysis(
        self,
        brief: CEOOutput,
        business: BusinessAnalystOutput,
        revision_instruction: Optional[str] = None,
    ) -> CompetitorAnalysisContext:
        return CompetitorAnalysisContext(
            objective=brief.objective,
            problem_statement=business.problem_statement,
            primary_customer=business.primary_customer,
            value_proposition=business.value_proposition,
            business_assumptions=business.business_assumptions,
            revision_instruction=revision_instruction,
        )

    def for_product_manager(
        self,
        brief: CEOOutput,
        business: BusinessAnalystOutput,
        market: MarketResearchOutput,
        competition: CompetitorAnalysisOutput,
        revision_instruction: Optional[str] = None,
    ) -> ProductManagerContext:
        return ProductManagerContext(
            objective=brief.objective,
            primary_customer=business.primary_customer,
            value_proposition=business.value_proposition,
            business_goals=business.business_goals,
            market_segments=[
                "{}: {}".format(segment.name, segment.pain)
                for segment in market.segments
            ],
            demand_signals=market.demand_signals,
            market_gap=competition.market_gap,
            differentiation=competition.differentiation,
            constraints=brief.constraints,
            revision_instruction=revision_instruction,
        )

    def for_technical_architect(
        self,
        brief: CEOOutput,
        product: ProductManagerOutput,
        revision_instruction: Optional[str] = None,
    ) -> TechnicalArchitectContext:
        return TechnicalArchitectContext(
            objective=brief.objective,
            mvp_outcome=product.mvp_outcome,
            user_stories=[
                "{}: {} -> {}".format(story.persona, story.need, story.outcome)
                for story in product.user_stories
            ],
            in_scope=product.in_scope,
            success_metrics=product.success_metrics,
            constraints=brief.constraints,
            revision_instruction=revision_instruction,
        )

    def for_go_to_market(
        self,
        brief: CEOOutput,
        business: BusinessAnalystOutput,
        market: MarketResearchOutput,
        competition: CompetitorAnalysisOutput,
        product: ProductManagerOutput,
        revision_instruction: Optional[str] = None,
    ) -> GoToMarketContext:
        return GoToMarketContext(
            primary_customer=business.primary_customer,
            value_proposition=business.value_proposition,
            market_segments=[segment.name for segment in market.segments],
            differentiation=competition.differentiation,
            mvp_outcome=product.mvp_outcome,
            in_scope=product.in_scope,
            success_metrics=product.success_metrics,
            constraints=brief.constraints,
            revision_instruction=revision_instruction,
        )

    def for_reviewer(
        self, artifacts: List[AgentArtifact], review_round: Literal[1, 2]
    ) -> ReviewerContext:
        return ReviewerContext(
            review_round=review_round,
            artifacts=[
                self._review_artifact(artifact)
                for artifact in self.latest_artifacts(artifacts)
            ],
        )

    def for_ceo_synthesis(
        self,
        artifacts: List[AgentArtifact],
        final_review_artifact: AgentArtifact,
        review: ReviewerOutput,
    ) -> CEOFinalContext:
        return CEOFinalContext(
            artifacts=[
                CEOFinalArtifactContext(
                    id=artifact.id,
                    artifact_type=artifact.artifact_type,
                    summary=self._summary(artifact),
                    confidence=int(artifact.payload.get("confidence", 0)),
                )
                for artifact in self.latest_artifacts(artifacts)
            ],
            final_review_artifact_id=final_review_artifact.id,
            review_assessment=review.executive_assessment,
            unresolved_risks=review.unresolved_risks,
        )

    @staticmethod
    def latest_artifacts(artifacts: List[AgentArtifact]) -> List[AgentArtifact]:
        latest: Dict[str, AgentArtifact] = {}
        for artifact in artifacts:
            current = latest.get(artifact.artifact_type)
            if current is None or artifact.version > current.version:
                latest[artifact.artifact_type] = artifact
        return list(latest.values())

    def _review_artifact(self, artifact: AgentArtifact) -> ReviewArtifactContext:
        payload = artifact.payload
        risks = payload.get("risks") or payload.get("technical_risks") or []
        return ReviewArtifactContext(
            id=artifact.id,
            agent_id=artifact.agent_id,
            artifact_type=artifact.artifact_type,
            version=artifact.version,
            source_artifact_ids=artifact.source_artifact_ids,
            summary=self._summary(artifact),
            confidence=int(payload.get("confidence", 0)),
            assumptions=list(payload.get("assumptions", [])),
            open_questions=list(payload.get("open_questions", [])),
            risks=list(risks),
        )

    @staticmethod
    def _summary(artifact: AgentArtifact) -> str:
        summary_fields = {
            "project-brief": "objective",
            "business-analysis": "value_proposition",
            "market-research": "market_summary",
            "competitor-analysis": "landscape_summary",
            "product-strategy": "product_thesis",
            "technical-architecture": "architecture_summary",
            "go-to-market": "positioning",
            "initial-review": "executive_assessment",
            "final-review": "executive_assessment",
            "ceo-recommendation": "recommendation",
        }
        field = summary_fields.get(artifact.artifact_type)
        value = artifact.payload.get(field, "") if field else ""
        return str(value) or "Typed artifact produced by {}".format(artifact.agent_id)
