import asyncio

from app.agents.business_analyst.agent import BusinessAnalystAgent
from app.agents.business_analyst.prompt import BUSINESS_ANALYST_SYSTEM_PROMPT
from app.agents.business_analyst.schemas import (
    BusinessAnalystContext,
    BusinessAnalystOutput,
)
from app.infrastructure.llm.fake import FakeStructuredClient
from app.llm.service import StructuredGenerator


def analyst_response():
    return {
        "problem_statement": "Engineering students struggle to turn explanations into repeatable problem-solving skill.",
        "primary_customer": "Engineering students in difficult foundational courses.",
        "user_and_buyer_distinction": "Students are the users; departments may become an expansion buyer after student validation.",
        "value_proposition": "Course-aware guided practice that builds transferable problem-solving skill.",
        "business_assumptions": [
            "Students experience the problem repeatedly during a course.",
            "Guided practice is more valuable than answer generation.",
        ],
        "business_goals": [
            "Validate repeated weekly use in one engineering course.",
            "Measure whether users complete guided practice sessions.",
        ],
        "confidence": 84,
        "open_questions": ["Which course creates the strongest initial urgency?"],
    }


def test_business_analyst_prompt_enforces_role_boundary() -> None:
    normalized = BUSINESS_ANALYST_SYSTEM_PROMPT.lower()
    assert "independent business analyst" in normalized
    assert "do not perform market research" in normalized
    assert "state assumptions" in normalized


def test_business_analyst_agent_uses_only_approved_brief_context() -> None:
    async def scenario() -> None:
        client = FakeStructuredClient({"BusinessAnalystOutput": analyst_response()})
        agent = BusinessAnalystAgent(StructuredGenerator(client))
        context = BusinessAnalystContext(
            objective="Validate whether guided practice improves concept mastery.",
            problem_hypothesis="Students struggle to convert explanations into skill.",
            target_users=["Engineering students"],
            constraints=["Validate one course first"],
            success_definition=["Students return for guided practice"],
        )

        result = await agent.run(context)

        assert isinstance(result, BusinessAnalystOutput)
        assert result.confidence == 84
        assert client.requests[0].context == context.model_dump(exclude_none=True)
        assert set(client.requests[0].context) == {
            "objective",
            "problem_hypothesis",
            "target_users",
            "constraints",
            "success_definition",
        }

    asyncio.run(scenario())
