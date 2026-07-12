from datetime import datetime, timezone

from app.application.report_exporter import MarkdownReportExporter
from app.domain.engagement import AgentArtifact, EngagementSnapshot
from app.domain.enums import EngagementStatus, ReportSectionStatus


def test_markdown_export_projects_completed_report_and_ceo_recommendation() -> None:
    snapshot = EngagementSnapshot.create(
        "eng-export",
        "A focused workflow assistant for independent clinics.",
    )
    snapshot.client = "Clinic Workflow Validation"
    snapshot.idea = "A clinic assistant <script>alert('export')</script>"
    snapshot.status = EngagementStatus.COMPLETED
    business = snapshot.report_sections[0]
    business.status = ReportSectionStatus.READY
    business.summary = "Clinics need a reliable repeated scheduling outcome."
    business.highlights = ["Narrow customer", "Measure repeat use"]
    business.confidence = 82
    snapshot.artifacts.append(
        AgentArtifact(
            id="artifact-final",
            agent_id="ceo",
            artifact_type="ceo-recommendation",
            created_at=datetime.now(timezone.utc),
            source_artifact_ids=["artifact-review"],
            payload={
                "launch_decision": "proceed_with_conditions",
                "recommendation": "Run a narrow validation pilot before expanding scope.",
                "key_decisions": ["Start narrow", "Gate expansion on repeat use"],
                "unresolved_risks": ["Willingness to pay is unvalidated"],
            },
        )
    )

    markdown = MarkdownReportExporter().export(snapshot)

    assert markdown.startswith("# Clinic Workflow Validation")
    assert "## Executive recommendation" in markdown
    assert "Proceed With Conditions" in markdown
    assert "Run a narrow validation pilot" in markdown
    assert "## 01. Business thesis" in markdown
    assert "Confidence: 82%" in markdown
    assert "- Measure repeat use" in markdown
    assert "<script>" not in markdown
    assert "&lt;script&gt;" in markdown
