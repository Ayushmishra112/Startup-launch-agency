from app.agents.business_analyst.schemas import BusinessAnalystOutput
from app.agents.ceo.schemas import CEOOutput
from app.agents.competitor_analysis.schemas import CompetitorAnalysisOutput
from app.agents.market_research.schemas import MarketResearchOutput
from app.agents.product_manager.schemas import ProductManagerOutput
from app.application.orchestration.context_builder import AgentContextBuilder


def test_specialist_contexts_are_explicit_allow_lists() -> None:
    brief = CEOOutput.model_validate(
        {
            "engagement_title": "Tutor",
            "objective": "Validate guided practice for engineering mastery.",
            "problem_hypothesis": "Students struggle to apply difficult engineering concepts.",
            "target_users": ["Engineering students"],
            "constraints": ["One course first"],
            "success_definition": ["Repeated guided-session completion"],
            "assignments": [
                {
                    "agent_key": "business-analyst",
                    "objective": "Define customer and value exchange clearly.",
                    "required_context_fields": ["objective"],
                }
            ],
            "confidence": 80,
            "open_questions": ["Who pays?"],
        }
    )
    business = BusinessAnalystOutput.model_validate(
        {
            "problem_statement": "Students struggle to turn explanations into repeatable skill.",
            "primary_customer": "Engineering students in gateway courses.",
            "user_and_buyer_distinction": "Students use it; departments may later buy it.",
            "value_proposition": "Guided practice builds transferable problem-solving skill.",
            "business_assumptions": ["The problem recurs weekly"],
            "business_goals": ["Validate repeated weekly use"],
            "confidence": 80,
            "open_questions": [],
        }
    )
    market = MarketResearchOutput.model_validate(
        {
            "market_summary": "Start with gateway engineering courses.",
            "segments": [
                {
                    "name": "Gateway-course students",
                    "pain": "Assessment pressure exposes weak application skill.",
                    "why_now": "AI study behavior is changing rapidly.",
                }
            ],
            "demand_signals": ["Repeated use of worked examples"],
            "market_sizing_hypothesis": "Size one course bottom-up after validating willingness to pay.",
            "trends": [],
            "risks": ["Answer tools may be preferred"],
            "confidence": 60,
            "assumptions": ["Pain recurs weekly"],
            "open_questions": [],
            "evidence_notes": ["No external evidence supplied"],
        }
    )
    competition = CompetitorAnalysisOutput.model_validate(
        {
            "landscape_summary": "Alternatives include answer tools and tutoring.",
            "alternatives": [
                {
                    "name": "Answer tools",
                    "category": "Software substitute",
                    "current_workflow": "Students request direct solutions when blocked.",
                    "strengths": ["Fast"],
                    "weaknesses": ["Weak mastery support"],
                }
            ],
            "market_gap": "Guidance that does not immediately reveal answers.",
            "differentiation": ["Measure mastery through guided practice"],
            "risks": ["Fast feature imitation"],
            "confidence": 65,
            "assumptions": ["Students use answer tools"],
            "open_questions": [],
        }
    )
    product = ProductManagerOutput.model_validate(
        {
            "product_thesis": "Prove mastery in one course first.",
            "mvp_outcome": "Complete a guided example and explain the next step independently.",
            "user_stories": [
                {
                    "persona": "Student",
                    "need": "Practice without receiving the answer immediately.",
                    "outcome": "Complete a guided solution and explain reasoning.",
                    "priority": "must",
                }
            ],
            "in_scope": ["One course"],
            "out_of_scope": ["Administration"],
            "roadmap": ["Pilot"],
            "success_metrics": ["Repeat use in seven days"],
            "risks": ["Users bypass guidance"],
            "confidence": 75,
            "assumptions": ["One course has enough demand"],
            "open_questions": [],
        }
    )
    builder = AgentContextBuilder()

    market_context = builder.for_market_research(brief, business).model_dump(exclude_none=True)
    competitor_context = builder.for_competitor_analysis(brief, business).model_dump(exclude_none=True)
    product_context = builder.for_product_manager(
        brief, business, market, competition
    ).model_dump(exclude_none=True)
    architect_context = builder.for_technical_architect(brief, product).model_dump(exclude_none=True)
    gtm_context = builder.for_go_to_market(
        brief, business, market, competition, product
    ).model_dump(exclude_none=True)

    assert set(market_context) == {
        "objective", "problem_statement", "target_users", "primary_customer", "business_assumptions"
    }
    assert set(competitor_context) == {
        "objective", "problem_statement", "primary_customer", "value_proposition", "business_assumptions"
    }
    assert set(product_context) == {
        "objective", "primary_customer", "value_proposition", "business_goals", "market_segments",
        "demand_signals", "market_gap", "differentiation", "constraints"
    }
    assert set(architect_context) == {
        "objective", "mvp_outcome", "user_stories", "in_scope", "success_metrics", "constraints"
    }
    assert set(gtm_context) == {
        "primary_customer", "value_proposition", "market_segments", "differentiation", "mvp_outcome",
        "in_scope", "success_metrics", "constraints"
    }
    for context in [market_context, competitor_context, product_context, architect_context, gtm_context]:
        assert "open_questions" not in context
        assert "confidence" not in context
        assert "artifacts" not in context
