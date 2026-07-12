from app.agents.ceo.schemas import CEOOutput
from app.application.orchestration.context_builder import AgentContextBuilder


def brief() -> CEOOutput:
    return CEOOutput.model_validate(
        {
            "engagement_title": "Engineering Mastery Tutor",
            "objective": "Validate whether guided practice improves concept mastery.",
            "problem_hypothesis": "Students struggle to convert explanations into skill.",
            "target_users": ["Engineering students"],
            "constraints": ["Validate one course first"],
            "success_definition": ["Students return for guided practice"],
            "assignments": [
                {
                    "agent_key": "business-analyst",
                    "objective": "Define customer, value exchange, assumptions, and goals.",
                    "required_context_fields": ["objective", "problem_hypothesis"],
                }
            ],
            "confidence": 80,
            "open_questions": ["Who pays first?"],
        }
    )


def test_business_analyst_context_is_an_explicit_allow_list() -> None:
    context = AgentContextBuilder().for_business_analyst(brief())
    data = context.model_dump(exclude_none=True)

    assert set(data) == {
        "objective",
        "problem_hypothesis",
        "target_users",
        "constraints",
        "success_definition",
    }
    assert "assignments" not in data
    assert "open_questions" not in data
    assert "confidence" not in data
    assert "engagement_title" not in data
