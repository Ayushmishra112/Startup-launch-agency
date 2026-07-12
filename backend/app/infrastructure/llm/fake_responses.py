from typing import Any, Dict, Mapping

from app.llm.ports import StructuredGenerationRequest


def fake_ceo_response(request: StructuredGenerationRequest) -> Mapping[str, Any]:
    idea = str(request.context["startup_idea"])
    concise_idea = idea[:800]
    return {
        "engagement_title": "Startup Validation Engagement",
        "objective": "Validate the highest-risk assumptions behind the proposed startup before expanding scope.",
        "problem_hypothesis": "The target user experiences a recurring problem that the proposed product may solve more effectively than the current workflow: {}".format(
            concise_idea
        ),
        "target_users": ["The primary user described in the startup idea"],
        "constraints": list(request.context.get("constraints", []))
        or ["Treat unsupported claims as hypotheses"],
        "success_definition": [
            "A clearly defined customer, problem, and measurable validation target"
        ],
        "assignments": [
            {
                "agent_key": "business-analyst",
                "objective": "Define the customer, value exchange, assumptions, and measurable business goals.",
                "required_context_fields": [
                    "objective",
                    "problem_hypothesis",
                    "target_users",
                    "constraints",
                    "success_definition",
                ],
            }
        ],
        "confidence": 72,
        "open_questions": ["Which user segment experiences the problem most frequently?"],
    }


def fake_business_analysis(
    request: StructuredGenerationRequest,
) -> Mapping[str, Any]:
    target_users = request.context.get("target_users", ["Primary user"])
    primary_customer = str(target_users[0])
    return {
        "problem_statement": str(request.context["problem_hypothesis"]),
        "primary_customer": primary_customer,
        "user_and_buyer_distinction": "The primary user is defined, but the economic buyer remains a hypothesis that must be validated.",
        "value_proposition": "A focused product that improves the user's current workflow and proves one measurable outcome before expansion.",
        "business_assumptions": [
            "The problem occurs often enough to motivate repeated use.",
            "The proposed outcome is meaningfully better than the current workflow.",
        ],
        "business_goals": [
            "Validate recurring problem frequency with the primary user segment.",
            "Measure repeated use of the core outcome.",
        ],
        "confidence": 70,
        "open_questions": ["Who is the first economic buyer, if different from the user?"],
    }


def fake_market_research(request: StructuredGenerationRequest) -> Mapping[str, Any]:
    return {
        "market_summary": "Validate demand first in the narrowest high-pain segment before making broad market claims.",
        "segments": [
            {
                "name": str(request.context["primary_customer"]),
                "pain": str(request.context["problem_statement"]),
                "why_now": "The proposed workflow can be tested quickly, while broader demand remains unverified.",
            }
        ],
        "demand_signals": ["Repeated use of existing workarounds should be measured directly."],
        "market_sizing_hypothesis": "Estimate reachable users bottom-up only after validating problem frequency and willingness to pay.",
        "trends": ["Users increasingly test AI-assisted workflows, but outcome quality remains uneven."],
        "risks": ["Observed interest may not translate into repeated use or payment."],
        "confidence": 62,
        "assumptions": list(request.context["business_assumptions"]),
        "open_questions": ["Which segment shows the highest problem frequency?"],
        "evidence_notes": ["No external source was supplied; findings are validation hypotheses."],
    }


def fake_competitor_analysis(request: StructuredGenerationRequest) -> Mapping[str, Any]:
    return {
        "landscape_summary": "The most important competitors are existing workflows and broad substitute products.",
        "alternatives": [
            {
                "name": "Current manual workflow",
                "category": "Workflow substitute",
                "current_workflow": "Users combine existing tools and manual effort to complete the job.",
                "strengths": ["Already adopted and understood"],
                "weaknesses": ["Fragmented experience and inconsistent outcomes"],
            }
        ],
        "market_gap": "A focused workflow that proves one measurable outcome with less friction.",
        "differentiation": ["Outcome measurement", "Focused end-to-end workflow"],
        "risks": ["Existing tools can copy surface-level features quickly."],
        "confidence": 64,
        "assumptions": list(request.context["business_assumptions"]),
        "open_questions": ["Which substitute is used most frequently today?"],
    }


def fake_product_manager(request: StructuredGenerationRequest) -> Mapping[str, Any]:
    output = {
        "product_thesis": "The MVP should prove one repeated user outcome before adding adjacent workflows.",
        "mvp_outcome": "The primary customer completes one focused workflow and receives a measurable result.",
        "user_stories": [
            {
                "persona": str(request.context["primary_customer"]),
                "need": "Complete the highest-priority job with less friction than the current workflow.",
                "outcome": "Finish one end-to-end workflow and understand the measured result.",
                "priority": "must",
            }
        ],
        "in_scope": ["One end-to-end core workflow", "Outcome instrumentation"],
        "out_of_scope": ["Adjacent personas", "Broad workflow expansion"],
        "roadmap": ["Concierge prototype", "Instrumented pilot", "Retention validation"],
        "success_metrics": ["Core workflow completion", "Repeat use within seven days"],
        "risks": ["Users may not repeat the core workflow."],
        "confidence": 73,
        "assumptions": ["The selected outcome is frequent and valuable enough to repeat."],
        "open_questions": ["What event best demonstrates a successful outcome?"],
    }
    if request.context.get("revision_instruction"):
        output["product_thesis"] = (
            "The revised MVP validates one repeated outcome through an explicit seven-day checkpoint."
        )
        output["in_scope"] = [
            "One end-to-end core workflow",
            "Seven-day repeat-use checkpoint",
        ]
        output["confidence"] = 79
    return output


def fake_technical_architect(request: StructuredGenerationRequest) -> Mapping[str, Any]:
    return {
        "architecture_summary": "A modular web application separates product workflow, model access, and telemetry.",
        "components": [
            {
                "name": "Core workflow service",
                "responsibility": "Execute the approved MVP workflow and record outcome events.",
                "technology": "Typed FastAPI application service",
            }
        ],
        "data_strategy": ["Store domain state separately from model-provider payloads."],
        "api_boundaries": ["Typed workflow API", "Provider-neutral structured model gateway"],
        "deployment_plan": ["Single managed deployment for the validation pilot"],
        "model_strategy": "Keep model access provider-neutral and evaluate output quality before optimizing cost.",
        "technical_risks": ["Model output quality may degrade the core user outcome."],
        "confidence": 76,
        "assumptions": ["Pilot traffic fits a single application deployment."],
        "open_questions": ["Which domain data requires stronger privacy controls?"],
    }


def fake_go_to_market(request: StructuredGenerationRequest) -> Mapping[str, Any]:
    return {
        "ideal_customer_profile": "Primary customer segment: {}".format(
            request.context["primary_customer"]
        ),
        "positioning": str(request.context["value_proposition"]),
        "pricing_hypotheses": ["Test willingness to pay only after repeated use is demonstrated."],
        "channels": ["Communities where the primary customer already performs the job"],
        "launch_plan": ["Recruit a concierge cohort", "Measure repeat use", "Test willingness to pay"],
        "experiments": [
            {
                "name": "Concierge validation cohort",
                "hypothesis": "The primary customer will repeat the core workflow within one week.",
                "metric": "Percentage of cohort users repeating the core workflow within seven days.",
            }
        ],
        "growth_loops": ["Successful users invite peers who share the same workflow."],
        "risks": ["The initial channel may produce interest without durable usage."],
        "confidence": 68,
        "assumptions": ["The primary customer can be recruited through an existing community."],
        "open_questions": ["Which channel reaches users at the moment of highest pain?"],
    }


def fake_reviewer(request: StructuredGenerationRequest) -> Mapping[str, Any]:
    artifacts = list(request.context["artifacts"])
    if request.context["review_round"] == 1:
        product = next(
            artifact
            for artifact in artifacts
            if artifact["artifact_type"] == "product-strategy"
        )
        business = next(
            artifact
            for artifact in artifacts
            if artifact["artifact_type"] == "business-analysis"
        )
        return {
            "status": "revision_required",
            "executive_assessment": "Product strategy needs one explicit repeat-use validation checkpoint.",
            "findings": [
                {
                    "id": "finding-repeat-use",
                    "severity": "major",
                    "category": "evidence_gap",
                    "description": "Repeat use is assumed but not represented as an MVP checkpoint.",
                    "artifact_ids": [business["id"], product["id"]],
                }
            ],
            "revision_requests": [
                {
                    "id": "revision-product",
                    "target_agent": "product-manager",
                    "target_artifact_id": product["id"],
                    "instruction": "Add a repeat-use validation checkpoint to the MVP strategy.",
                    "severity": "major",
                }
            ],
            "unresolved_risks": ["Repeat use is unvalidated"],
            "confidence": 82,
            "assumptions": [],
            "open_questions": [],
        }
    return {
        "status": "approved",
        "executive_assessment": "The targeted product revision closes the material evidence gap.",
        "findings": [],
        "revision_requests": [],
        "unresolved_risks": ["Willingness to pay remains unvalidated"],
        "confidence": 88,
        "assumptions": [],
        "open_questions": [],
    }


def fake_ceo_final(request: StructuredGenerationRequest) -> Mapping[str, Any]:
    artifacts = list(request.context["artifacts"])
    product = next(
        artifact
        for artifact in artifacts
        if artifact["artifact_type"] == "product-strategy"
    )
    review_id = str(request.context["final_review_artifact_id"])
    return {
        "launch_decision": "proceed_with_conditions",
        "recommendation": "Run a narrow validation pilot and require repeat use before expanding scope.",
        "key_decisions": ["Start narrow", "Gate expansion on seven-day repeat use"],
        "unresolved_risks": list(request.context["unresolved_risks"]),
        "next_30_day_plan": [
            {
                "week": 1,
                "action": "Recruit a focused validation cohort for the core workflow.",
                "success_signal": "Qualified users begin the instrumented core workflow.",
                "source_artifact_ids": [product["id"], review_id],
            }
        ],
        "confidence": 86,
        "source_artifact_ids": [product["id"], review_id],
        "assumptions": ["The revised product artifact is implemented faithfully"],
        "open_questions": [],
    }


DEFAULT_FAKE_RESPONSES: Dict[str, Any] = {
    "CEOOutput": fake_ceo_response,
    "BusinessAnalystOutput": fake_business_analysis,
    "MarketResearchOutput": fake_market_research,
    "CompetitorAnalysisOutput": fake_competitor_analysis,
    "ProductManagerOutput": fake_product_manager,
    "TechnicalArchitectOutput": fake_technical_architect,
    "GoToMarketOutput": fake_go_to_market,
    "ReviewerOutput": fake_reviewer,
    "CEOFinalOutput": fake_ceo_final,
}
