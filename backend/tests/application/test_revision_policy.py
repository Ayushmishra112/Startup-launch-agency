import pytest

from app.agents.reviewer.schemas import ReviewerOutput
from app.application.orchestration.revision_policy import RevisionPolicy


def review() -> ReviewerOutput:
    return ReviewerOutput.model_validate(
        {
            "status": "revision_required",
            "executive_assessment": "Several targeted corrections are required before final synthesis.",
            "findings": [],
            "revision_requests": [
                {
                    "id": "major-product",
                    "target_agent": "product-manager",
                    "target_artifact_id": "artifact-05",
                    "instruction": "Add an explicit validation checkpoint for repeat use.",
                    "severity": "major",
                },
                {
                    "id": "minor-business",
                    "target_agent": "business-analyst",
                    "target_artifact_id": "artifact-02",
                    "instruction": "Clarify the primary customer's repeated problem.",
                    "severity": "minor",
                },
                {
                    "id": "major-gtm",
                    "target_agent": "go-to-market",
                    "target_artifact_id": "artifact-07",
                    "instruction": "Reframe pricing as a willingness-to-pay experiment.",
                    "severity": "major",
                },
            ],
            "unresolved_risks": [],
            "confidence": 80,
            "assumptions": [],
            "open_questions": [],
        }
    )


def test_revision_policy_orders_requests_by_dependency_before_severity() -> None:
    selected = RevisionPolicy().select(review(), review_round=1)

    assert [request.id for request in selected] == [
        "minor-business",
        "major-product",
        "major-gtm",
    ]


def test_revision_policy_never_routes_a_second_round() -> None:
    assert RevisionPolicy().select(review(), review_round=2) == []


def test_revision_policy_rejects_round_two_revisions_and_unknown_references() -> None:
    policy = RevisionPolicy()
    allowed = {
        "artifact-02": "business-analyst",
        "artifact-05": "product-manager",
        "artifact-07": "go-to-market",
    }
    with pytest.raises(ValueError, match="final review must be approved"):
        policy.validate(review(), allowed, review_round=2)

    payload = review().model_dump()
    payload["findings"] = [
        {
            "id": "unknown-source",
            "severity": "major",
            "category": "evidence_gap",
            "description": "The finding cites an artifact outside the review context.",
            "artifact_ids": ["artifact-999"],
        }
    ]
    with pytest.raises(ValueError, match="unknown artifact"):
        policy.validate(
            ReviewerOutput.model_validate(payload),
            allowed,
            review_round=1,
        )
