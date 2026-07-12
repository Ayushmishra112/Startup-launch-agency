from datetime import datetime, timezone

from app.agents.reviewer.schemas import ReviewerOutput
from app.application.orchestration.context_builder import AgentContextBuilder
from app.domain.engagement import AgentArtifact


def artifact(
    artifact_id: str,
    agent_id: str,
    artifact_type: str,
    payload: dict,
    version: int = 1,
) -> AgentArtifact:
    return AgentArtifact(
        id=artifact_id,
        agent_id=agent_id,
        artifact_type=artifact_type,
        version=version,
        created_at=datetime.now(timezone.utc),
        source_artifact_ids=[],
        payload=payload,
    )


def test_review_and_ceo_contexts_use_latest_typed_artifact_summaries() -> None:
    older = artifact(
        "artifact-05",
        "product-manager",
        "product-strategy",
        {
            "product_thesis": "Old strategy",
            "confidence": 60,
            "assumptions": ["Old assumption"],
            "open_questions": [],
            "risks": ["Old risk"],
        },
    )
    revised = artifact(
        "artifact-09",
        "product-manager",
        "product-strategy",
        {
            "product_thesis": "Revised strategy validates repeat use.",
            "confidence": 78,
            "assumptions": ["Repeat use remains a hypothesis"],
            "open_questions": ["What proves retention?"],
            "risks": ["Users may not return"],
        },
        version=2,
    )
    review_artifact = artifact(
        "artifact-10",
        "reviewer",
        "final-review",
        {"executive_assessment": "No blocking contradiction remains.", "confidence": 85},
        version=2,
    )
    review = ReviewerOutput.model_validate(
        {
            "status": "approved",
            "executive_assessment": "No blocking contradiction remains.",
            "findings": [],
            "revision_requests": [],
            "unresolved_risks": ["Willingness to pay is unvalidated"],
            "confidence": 85,
            "assumptions": [],
            "open_questions": [],
        }
    )
    builder = AgentContextBuilder()

    review_context = builder.for_reviewer([older, revised], review_round=2)
    ceo_context = builder.for_ceo_synthesis([revised], review_artifact, review)

    assert len(review_context.artifacts) == 1
    assert review_context.artifacts[0].id == "artifact-09"
    assert review_context.artifacts[0].summary == "Revised strategy validates repeat use."
    assert ceo_context.artifacts[0].id == "artifact-09"
    assert ceo_context.final_review_artifact_id == "artifact-10"
    assert "payload" not in ceo_context.model_dump()
