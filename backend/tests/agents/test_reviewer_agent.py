import asyncio

import pytest
from pydantic import ValidationError

from app.agents.reviewer.agent import ReviewerAgent
from app.agents.reviewer.prompt import REVIEWER_SYSTEM_PROMPT
from app.agents.reviewer.schemas import ReviewArtifactContext, ReviewerContext, ReviewerOutput
from app.infrastructure.llm.fake import FakeStructuredClient
from app.llm.service import StructuredGenerator


def reviewer_response(status: str = "revision_required"):
    revisions = (
        [
            {
                "id": "revision-product-01",
                "target_agent": "product-manager",
                "target_artifact_id": "artifact-05",
                "instruction": "Add an explicit validation checkpoint for the unverified repeat-use assumption.",
                "severity": "major",
            }
        ]
        if status == "revision_required"
        else []
    )
    return {
        "status": status,
        "executive_assessment": "The strategy is coherent, but product scope treats repeat use as proven rather than an experiment.",
        "findings": [
            {
                "id": "finding-01",
                "severity": "major",
                "category": "evidence_gap",
                "description": "Repeat use is an assumption but the MVP lacks a validation checkpoint.",
                "artifact_ids": ["artifact-02", "artifact-05"],
            }
        ],
        "revision_requests": revisions,
        "unresolved_risks": ["Repeat use remains unvalidated"],
        "confidence": 83,
        "assumptions": ["Artifact summaries accurately represent their typed payloads"],
        "open_questions": [],
    }


def context() -> ReviewerContext:
    artifact = ReviewArtifactContext(
        id="artifact-05",
        agent_id="product-manager",
        artifact_type="product-strategy",
        version=1,
        source_artifact_ids=["artifact-01", "artifact-02", "artifact-03", "artifact-04"],
        summary="MVP proves one repeated outcome.",
        confidence=73,
        assumptions=["Users repeat the workflow"],
        open_questions=["What proves repeat use?"],
        risks=["Users may not return"],
    )
    return ReviewerContext(review_round=1, artifacts=[artifact])


def test_reviewer_agent_receives_only_typed_artifact_summaries() -> None:
    async def scenario() -> None:
        client = FakeStructuredClient({"ReviewerOutput": reviewer_response()})
        agent = ReviewerAgent(StructuredGenerator(client))

        result = await agent.run(context())

        assert isinstance(result, ReviewerOutput)
        assert result.revision_requests[0].target_agent == "product-manager"
        assert client.requests[0].context == context().model_dump()
        assert "messages" not in client.requests[0].context
        assert "system_prompts" not in client.requests[0].context

    asyncio.run(scenario())


def test_reviewer_output_enforces_status_revision_consistency() -> None:
    missing = reviewer_response("revision_required")
    missing["revision_requests"] = []
    with pytest.raises(ValidationError, match="requires at least one revision request"):
        ReviewerOutput.model_validate(missing)

    contradictory = reviewer_response("approved")
    contradictory["revision_requests"] = reviewer_response()["revision_requests"]
    with pytest.raises(ValidationError, match="cannot include revision requests"):
        ReviewerOutput.model_validate(contradictory)

    duplicate = reviewer_response()
    duplicate["revision_requests"] = [
        duplicate["revision_requests"][0],
        {
            **duplicate["revision_requests"][0],
            "id": "revision-product-02",
            "instruction": "Also clarify the repeat-use success threshold.",
        },
    ]
    with pytest.raises(ValidationError, match="one consolidated revision request per target"):
        ReviewerOutput.model_validate(duplicate)


def test_reviewer_prompt_requires_targeted_challenges_without_rewriting() -> None:
    normalized = REVIEWER_SYSTEM_PROMPT.lower()
    assert "contradictions" in normalized
    assert "do not rewrite specialist work" in normalized
    assert "targeted revision" in normalized
