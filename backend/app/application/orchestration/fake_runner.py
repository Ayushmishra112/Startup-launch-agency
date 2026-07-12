import asyncio
from datetime import datetime, timezone
from typing import List, NamedTuple, Optional

from app.domain.engagement import DiscussionMessage, EngagementSnapshot
from app.domain.enums import AgentStatus, EngagementStatus, ReportSectionStatus
from app.domain.events import (
    AgentStatusPayload,
    EngagementUpdatedPayload,
    EventPayload,
    EventType,
    MessageCreatedPayload,
    ReportSectionPayload,
)
from app.domain.ports import EngagementRepository, EventBroker


class SpecialistStep(NamedTuple):
    agent_id: str
    section_id: str
    phase: str
    task: str
    confidence: int
    kind: str
    message: str
    summary: str
    highlights: List[str]


BUSINESS = SpecialistStep(
    "business-analyst",
    "business",
    "Business framing",
    "Defining customer and value exchange",
    90,
    "finding",
    "I separated the user, beneficiary, and economic buyer. The first validation target is whether the problem recurs often enough to support a focused product.",
    "The business thesis distinguishes the user from the buyer and makes recurring problem validation the first gate.",
    ["Define user and buyer separately", "Validate problem frequency", "Set one measurable business goal"],
)
MARKET = SpecialistStep(
    "market-research",
    "market",
    "Market validation",
    "Testing demand and segment assumptions",
    82,
    "challenge",
    "I would not lead with a top-down market number. We should validate the highest-pain segment first, then size the reachable market from observed behavior.",
    "Market sizing remains a hypothesis until the team validates a reachable high-pain segment.",
    ["Start with a narrow high-pain segment", "Use behavior before broad TAM claims", "Document evidence gaps"],
)
COMPETITION = SpecialistStep(
    "competitor-analysis",
    "competition",
    "Market validation",
    "Mapping substitutes and differentiation",
    85,
    "finding",
    "The strongest competitors may be existing workflows rather than direct products. Differentiation must describe a measurable outcome, not simply the use of AI.",
    "The competitive position focuses on replacing an existing workflow with a measurable advantage.",
    ["Include non-software substitutes", "Avoid AI as the differentiator", "Prove one outcome advantage"],
)
PRODUCT = SpecialistStep(
    "product-manager",
    "product",
    "Product definition",
    "Reducing the concept to a testable MVP",
    88,
    "decision",
    "I reduced the MVP to one complete user outcome. Secondary workflows stay outside v1 until the core behavior shows repeat use.",
    "The MVP delivers one complete outcome and deliberately excludes secondary workflows.",
    ["One end-to-end user outcome", "Instrument repeat behavior", "Defer expansion features"],
)
TECHNICAL = SpecialistStep(
    "technical-architect",
    "technical",
    "Launch planning",
    "Designing a lean modular architecture",
    80,
    "finding",
    "The first architecture should optimize for evaluation and replaceability. Model access, domain data, and product logic remain separate boundaries.",
    "A modular architecture isolates model access, domain context, and product behavior for fast evaluation.",
    ["Provider-neutral model boundary", "Observable domain events", "Simple deployment before scale work"],
)
GTM = SpecialistStep(
    "go-to-market",
    "gtm",
    "Launch planning",
    "Designing the validation and launch motion",
    81,
    "decision",
    "The launch should begin where target users already attempt this job. Pricing follows demonstrated value rather than preceding validation.",
    "The launch motion starts in existing user workflows and treats pricing as a tested hypothesis.",
    ["Recruit through existing workflows", "Run a concierge validation cohort", "Test willingness to pay"],
)
REVIEW = SpecialistStep(
    "reviewer",
    "review",
    "Independent review",
    "Checking evidence, consistency, and risk",
    87,
    "challenge",
    "The recommendation is internally consistent, but market size and pricing remain explicitly unvalidated. Those claims should stay framed as experiments, not conclusions.",
    "Independent review found no blocking contradiction and preserved market size and pricing as open hypotheses.",
    ["No blocking contradiction", "Market size remains unverified", "Pricing requires a live experiment"],
)


class FakeEngagementRunner:
    def __init__(
        self,
        repository: EngagementRepository,
        broker: EventBroker,
        step_delay: float = 0.65,
    ) -> None:
        self._repository = repository
        self._broker = broker
        self._step_delay = step_delay

    async def run(self, engagement_id: str) -> None:
        engagement = await self._require(engagement_id)
        client = "Project {}".format(engagement_id[-6:].upper())
        await self._update_engagement(engagement_id, "CEO briefing", client)
        await self._message(
            engagement_id,
            "ceo",
            "assignment",
            'Agency received: "{}" I am assigning the business thesis first, then market and competitor validation.'.format(
                engagement.idea
            ),
            "Assignment · Project brief",
        )
        await self._pause()

        await self._run_group(engagement_id, [BUSINESS])
        await self.run_remaining(engagement_id, client)

    async def run_remaining(self, engagement_id: str, client: str) -> None:
        await self._run_group(engagement_id, [MARKET, COMPETITION])
        await self._run_group(engagement_id, [PRODUCT])
        await self._run_group(engagement_id, [TECHNICAL, GTM])
        await self.run_review_and_complete(engagement_id, client)

    async def run_review_and_complete(self, engagement_id: str, client: str) -> None:
        await self._run_group(engagement_id, [REVIEW])

        await self._update_engagement(engagement_id, "Executive synthesis", client)
        await self._message(
            engagement_id,
            "ceo",
            "decision",
            "The agency recommends a focused validation sprint: prove the recurring problem, one complete outcome, and willingness to pay before expanding scope.",
            "Decision · Executive recommendation",
        )
        await self._status(
            engagement_id,
            "ceo",
            AgentStatus.COMPLETED,
            "Final recommendation delivered",
            89,
        )
        await self._complete(engagement_id, client)

    async def _run_group(self, engagement_id: str, steps: List[SpecialistStep]) -> None:
        await self._update_engagement(engagement_id, steps[0].phase)
        for step in steps:
            await self._status(
                engagement_id, step.agent_id, AgentStatus.WORKING, step.task, None
            )
        await self._pause()
        for step in steps:
            await self._message(
                engagement_id,
                step.agent_id,
                step.kind,
                step.message,
                "{} · {}".format(step.kind.title(), step.section_id.replace("-", " ").title()),
            )
            await self._section(engagement_id, step)
            await self._status(
                engagement_id,
                step.agent_id,
                AgentStatus.COMPLETED,
                "{} delivered".format(step.section_id.replace("-", " ").title()),
                step.confidence,
            )
            await self._pause()

    async def _require(self, engagement_id: str) -> EngagementSnapshot:
        engagement = await self._repository.get(engagement_id)
        if engagement is None:
            raise KeyError(engagement_id)
        return engagement

    async def _publish_and_save(
        self, engagement: EngagementSnapshot, event_type: EventType, payload: EventPayload
    ) -> None:
        event = await self._broker.publish(engagement.id, event_type, payload)
        engagement.last_event_id = event.event_id
        engagement.updated_at = event.timestamp
        await self._repository.save(engagement)

    async def _update_engagement(
        self, engagement_id: str, phase: str, client: Optional[str] = None
    ) -> None:
        engagement = await self._require(engagement_id)
        engagement.phase = phase
        if client:
            engagement.client = client
        await self._publish_and_save(
            engagement,
            EventType.ENGAGEMENT_UPDATED,
            EngagementUpdatedPayload(
                status=engagement.status, phase=engagement.phase, client=engagement.client
            ),
        )

    async def _status(
        self,
        engagement_id: str,
        agent_id: str,
        status: AgentStatus,
        current_task: str,
        confidence: Optional[int],
    ) -> None:
        engagement = await self._require(engagement_id)
        agent = engagement.agents[agent_id]
        agent.status = status
        agent.current_task = current_task
        agent.confidence = confidence
        await self._publish_and_save(
            engagement,
            EventType.AGENT_STATUS_CHANGED,
            AgentStatusPayload(
                agent_id=agent_id,
                status=status,
                current_task=current_task,
                confidence=confidence,
            ),
        )

    async def _message(
        self,
        engagement_id: str,
        agent_id: str,
        kind: str,
        text: str,
        reference: str,
    ) -> None:
        engagement = await self._require(engagement_id)
        agent = engagement.agents[agent_id]
        message = DiscussionMessage(
            id="msg-{:02d}".format(len(engagement.messages) + 1),
            sender_id=agent.id,
            sender_name=agent.name,
            sender_title=agent.title,
            initials=agent.initials,
            kind=kind,
            timestamp=datetime.now(timezone.utc),
            message=text,
            reference=reference,
        )
        engagement.messages.append(message)
        await self._publish_and_save(
            engagement, EventType.MESSAGE_CREATED, MessageCreatedPayload(message=message)
        )

    async def _section(self, engagement_id: str, step: SpecialistStep) -> None:
        engagement = await self._require(engagement_id)
        section = next(item for item in engagement.report_sections if item.id == step.section_id)
        section.status = ReportSectionStatus.READY
        section.summary = step.summary
        section.highlights = step.highlights
        section.confidence = step.confidence
        section.updated_at = datetime.now(timezone.utc)
        engagement.completed_sections = sum(
            item.status == ReportSectionStatus.READY for item in engagement.report_sections
        )
        await self._publish_and_save(
            engagement,
            EventType.REPORT_SECTION_UPDATED,
            ReportSectionPayload(
                section=section, completed_sections=engagement.completed_sections
            ),
        )

    async def _complete(self, engagement_id: str, client: str) -> None:
        engagement = await self._require(engagement_id)
        engagement.status = EngagementStatus.COMPLETED
        engagement.phase = "Recommendation ready"
        await self._publish_and_save(
            engagement,
            EventType.ENGAGEMENT_COMPLETED,
            EngagementUpdatedPayload(
                status=engagement.status, phase=engagement.phase, client=client
            ),
        )

    async def _pause(self) -> None:
        if self._step_delay > 0:
            await asyncio.sleep(self._step_delay)
