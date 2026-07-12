from typing import Dict, List

from app.agents.reviewer.schemas import ReviewerOutput, RevisionRequest


class RevisionPolicy:
    _priority: Dict[str, int] = {"blocking": 0, "major": 1, "minor": 2}
    _dependency_order: Dict[str, int] = {
        "business-analyst": 0,
        "market-research": 1,
        "competitor-analysis": 1,
        "product-manager": 2,
        "technical-architect": 3,
        "go-to-market": 3,
    }

    def select(
        self, review: ReviewerOutput, review_round: int
    ) -> List[RevisionRequest]:
        if review_round != 1 or review.status != "revision_required":
            return []

        return sorted(
            review.revision_requests,
            key=lambda item: (
                self._dependency_order[item.target_agent],
                self._priority[item.severity],
                item.id,
            ),
        )

    def validate(
        self,
        review: ReviewerOutput,
        allowed_artifacts: Dict[str, str],
        review_round: int,
    ) -> None:
        if review_round == 2 and review.status != "approved":
            raise ValueError("final review must be approved before CEO synthesis")
        for finding in review.findings:
            if not set(finding.artifact_ids).issubset(allowed_artifacts):
                raise ValueError("review finding referenced an unknown artifact")
        for request in review.revision_requests:
            target_agent = allowed_artifacts.get(request.target_artifact_id)
            if target_agent is None:
                raise ValueError("revision request referenced an unknown artifact")
            if target_agent != request.target_agent:
                raise ValueError("revision target does not own the referenced artifact")
