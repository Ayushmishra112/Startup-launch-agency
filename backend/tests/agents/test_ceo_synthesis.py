import asyncio

from app.agents.ceo.agent import CEOAgent
from app.agents.ceo.prompt import CEO_SYNTHESIS_SYSTEM_PROMPT
from app.agents.ceo.schemas import (
    CEOFinalArtifactContext,
    CEOFinalContext,
    CEOFinalOutput,
)
from app.infrastructure.llm.fake import FakeStructuredClient
from app.llm.service import StructuredGenerator


def test_ceo_synthesis_uses_only_final_artifacts_and_review() -> None:
    async def scenario() -> None:
        response = {
            "launch_decision": "proceed_with_conditions",
            "recommendation": "Run a narrow validation pilot before expanding product or market scope.",
            "key_decisions": ["Start with one high-pain segment", "Measure repeat use before pricing"],
            "unresolved_risks": ["Willingness to pay remains unvalidated"],
            "next_30_day_plan": [
                {
                    "week": 1,
                    "action": "Recruit a concierge validation cohort.",
                    "success_signal": "Ten qualified users begin the core workflow.",
                    "source_artifact_ids": ["artifact-08"],
                }
            ],
            "confidence": 84,
            "source_artifact_ids": ["artifact-08", "artifact-09"],
            "assumptions": ["The final review captures material contradictions"],
            "open_questions": ["What willingness-to-pay signal is strongest?"],
        }
        client = FakeStructuredClient({"CEOFinalOutput": response})
        agent = CEOAgent(StructuredGenerator(client))
        context = CEOFinalContext(
            artifacts=[
                CEOFinalArtifactContext(
                    id="artifact-08",
                    artifact_type="product-strategy",
                    summary="Revised product strategy adds a repeat-use checkpoint.",
                    confidence=78,
                )
            ],
            final_review_artifact_id="artifact-09",
            review_assessment="No blocking contradictions remain after revision.",
            unresolved_risks=["Willingness to pay remains unvalidated"],
        )

        result = await agent.synthesize(context)

        assert isinstance(result, CEOFinalOutput)
        assert result.launch_decision == "proceed_with_conditions"
        assert client.requests[0].context == context.model_dump()
        assert "messages" not in client.requests[0].context

    asyncio.run(scenario())


def test_ceo_synthesis_prompt_forbids_missing_specialist_analysis() -> None:
    normalized = CEO_SYNTHESIS_SYSTEM_PROMPT.lower()
    assert "do not create missing specialist analysis" in normalized
    assert "artifact references" in normalized
