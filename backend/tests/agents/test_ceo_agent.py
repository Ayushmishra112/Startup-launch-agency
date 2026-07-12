import asyncio

import pytest
from pydantic import ValidationError

from app.agents.ceo.agent import CEOAgent
from app.agents.ceo.prompt import CEO_SYSTEM_PROMPT
from app.agents.ceo.schemas import CEOInput, CEOOutput
from app.infrastructure.llm.fake import FakeStructuredClient
from app.llm.service import StructuredGenerator


def ceo_response():
    return {
        "engagement_title": "Engineering Mastery Tutor",
        "objective": "Validate whether guided practice improves concept mastery.",
        "problem_hypothesis": "Engineering students struggle to convert explanations into repeatable problem-solving skill.",
        "target_users": ["Engineering students in difficult foundational courses"],
        "constraints": ["Validate one course before expanding"],
        "success_definition": ["Students complete repeated guided practice sessions"],
        "assignments": [
            {
                "agent_key": "business-analyst",
                "objective": "Define the customer, value exchange, assumptions, and business goals.",
                "required_context_fields": [
                    "objective",
                    "problem_hypothesis",
                    "target_users",
                    "constraints",
                    "success_definition",
                ],
            }
        ],
        "confidence": 82,
        "open_questions": ["Who pays first: students or departments?"],
    }


def test_ceo_prompt_is_coordinator_only() -> None:
    normalized = CEO_SYSTEM_PROMPT.lower()
    assert "coordinator" in normalized
    assert "do not perform business analysis" in normalized
    assert "do not invent market" in normalized


def test_ceo_agent_passes_only_intake_context_and_returns_typed_brief() -> None:
    async def scenario() -> None:
        client = FakeStructuredClient({"CEOOutput": ceo_response()})
        agent = CEOAgent(StructuredGenerator(client))
        payload = CEOInput(
            startup_idea="An AI tutor for engineering students using guided practice.",
            constraints=["Hackathon demo must be understandable in under two minutes"],
        )

        result = await agent.run(payload)

        assert isinstance(result, CEOOutput)
        assert result.assignments[0].agent_key == "business-analyst"
        assert client.requests[0].context == {
            "startup_idea": payload.startup_idea,
            "constraints": payload.constraints,
        }
        assert "conversation" not in client.requests[0].context
        assert "report_sections" not in client.requests[0].context

    asyncio.run(scenario())


@pytest.mark.parametrize("business_assignment_count", [0, 2])
def test_ceo_output_requires_exactly_one_business_analyst_assignment(
    business_assignment_count: int,
) -> None:
    payload = ceo_response()
    assignment = payload["assignments"][0]
    if business_assignment_count == 0:
        non_business = dict(assignment)
        non_business["agent_key"] = "market-research"
        payload["assignments"] = [non_business]
    else:
        payload["assignments"] = [
            dict(assignment) for _ in range(business_assignment_count)
        ]

    with pytest.raises(ValidationError, match="exactly one business-analyst"):
        CEOOutput.model_validate(payload)
