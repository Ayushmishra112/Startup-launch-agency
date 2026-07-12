import asyncio

import pytest

from app.domain.engagement import EngagementSnapshot
from app.domain.enums import AgentStatus, EngagementStatus
from app.infrastructure.repositories.memory import InMemoryEngagementRepository


def test_new_engagement_has_complete_agency_and_queued_report() -> None:
    engagement = EngagementSnapshot.create(
        engagement_id="eng-test",
        idea="An AI tutor for engineering students that uses guided practice.",
    )

    assert engagement.status == EngagementStatus.ACTIVE
    assert len(engagement.agents) == 8
    assert engagement.agents["ceo"].status == AgentStatus.WORKING
    assert all(
        agent.status == AgentStatus.WAITING
        for key, agent in engagement.agents.items()
        if key != "ceo"
    )
    assert len(engagement.report_sections) == 7
    assert engagement.last_event_id == 0


def test_repository_saves_returns_and_updates_engagements() -> None:
    async def scenario() -> None:
        repository = InMemoryEngagementRepository()
        engagement = EngagementSnapshot.create(
            engagement_id="eng-test",
            idea="An AI tutor for engineering students that uses guided practice.",
        )

        await repository.add(engagement)
        stored = await repository.get("eng-test")
        assert stored is not None
        assert stored.idea == engagement.idea

        stored.status = EngagementStatus.COMPLETED
        await repository.save(stored)
        updated = await repository.get("eng-test")
        assert updated is not None
        assert updated.status == EngagementStatus.COMPLETED

        with pytest.raises(ValueError, match="already exists"):
            await repository.add(engagement)

    asyncio.run(scenario())


def test_repository_returns_copies_not_shared_mutable_state() -> None:
    async def scenario() -> None:
        repository = InMemoryEngagementRepository()
        engagement = EngagementSnapshot.create(
            engagement_id="eng-test",
            idea="An AI tutor for engineering students that uses guided practice.",
        )
        await repository.add(engagement)

        first = await repository.get("eng-test")
        assert first is not None
        first.phase = "mutated outside repository"

        second = await repository.get("eng-test")
        assert second is not None
        assert second.phase != first.phase

    asyncio.run(scenario())
