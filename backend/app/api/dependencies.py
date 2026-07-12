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
from app.core.config import settings
from app.infrastructure.events.in_memory import InMemoryEventBroker
from app.infrastructure.llm.factory import build_structured_client
from app.infrastructure.repositories.memory import InMemoryEngagementRepository
from app.infrastructure.repositories.sqlite import SQLiteEngagementRepository
from app.domain.ports import EngagementRepository
from app.llm.service import StructuredGenerator

repository: EngagementRepository
if settings.repository_backend == "sqlite":
    repository = SQLiteEngagementRepository(settings.database_path)
else:
    repository = InMemoryEngagementRepository()
event_broker = InMemoryEventBroker()
structured_client = build_structured_client(settings)
structured_generator = StructuredGenerator(
    structured_client,
    validation_retries=settings.llm_validation_retries,
)
ceo_agent = CEOAgent(structured_generator)
business_analyst_agent = BusinessAnalystAgent(structured_generator)
market_research_agent = MarketResearchAgent(structured_generator)
competitor_analysis_agent = CompetitorAnalysisAgent(structured_generator)
product_manager_agent = ProductManagerAgent(structured_generator)
technical_architect_agent = TechnicalArchitectAgent(structured_generator)
go_to_market_agent = GoToMarketAgent(structured_generator)
reviewer_agent = ReviewerAgent(structured_generator)
runner = AgentEngagementRunner(
    repository=repository,
    broker=event_broker,
    ceo=ceo_agent,
    business_analyst=business_analyst_agent,
    market_research=market_research_agent,
    competitor_analysis=competitor_analysis_agent,
    product_manager=product_manager_agent,
    technical_architect=technical_architect_agent,
    go_to_market=go_to_market_agent,
    reviewer=reviewer_agent,
    revision_policy=RevisionPolicy(),
    context_builder=AgentContextBuilder(),
    step_delay=settings.demo_step_delay,
)
engagement_service = EngagementService(repository, event_broker, runner)


def get_engagement_service() -> EngagementService:
    return engagement_service


def get_event_broker() -> InMemoryEventBroker:
    return event_broker
