from typing import Any, Dict, List, Optional

from app.domain.engagement import AgentArtifact, EngagementSnapshot
from app.domain.enums import ReportSectionStatus


class MarkdownReportExporter:
    def export(self, engagement: EngagementSnapshot) -> str:
        recommendation = self._recommendation(engagement.artifacts)
        lines = [
            "# {}".format(self._single_line(engagement.client)),
            "",
            "**Engagement:** `{}`  ".format(engagement.id),
            "**Status:** {}  ".format(engagement.status.value.title()),
            "**Startup idea:** {}".format(self._single_line(engagement.idea)),
            "",
        ]
        if recommendation is not None:
            lines.extend(self._render_recommendation(recommendation.payload))

        for section in engagement.report_sections:
            if section.status != ReportSectionStatus.READY:
                continue
            lines.extend(
                [
                    "## {}. {}".format(section.number, section.title),
                    "",
                    self._safe(section.summary),
                    "",
                ]
            )
            if section.confidence is not None:
                lines.append("**Confidence: {}%**".format(section.confidence))
                lines.append("")
            lines.extend("- {}".format(self._safe(item)) for item in section.highlights)
            lines.append("")

        return "\n".join(lines).rstrip() + "\n"

    @staticmethod
    def _recommendation(
        artifacts: List[AgentArtifact],
    ) -> Optional[AgentArtifact]:
        candidates = [
            artifact
            for artifact in artifacts
            if artifact.artifact_type == "ceo-recommendation"
        ]
        return max(candidates, key=lambda artifact: artifact.version) if candidates else None

    def _render_recommendation(self, payload: Dict[str, Any]) -> List[str]:
        decision = self._safe(payload.get("launch_decision", "pending")).replace("_", " ").title()
        recommendation = self._safe(
            payload.get("recommendation", "No recommendation available.")
        )
        lines = [
            "## Executive recommendation",
            "",
            "**Decision: {}**".format(decision),
            "",
            recommendation,
            "",
        ]
        decisions = payload.get("key_decisions", [])
        if isinstance(decisions, list) and decisions:
            lines.extend(["### Key decisions", ""])
            lines.extend("- {}".format(self._safe(item)) for item in decisions)
            lines.append("")
        risks = payload.get("unresolved_risks", [])
        if isinstance(risks, list) and risks:
            lines.extend(["### Unresolved risks", ""])
            lines.extend("- {}".format(self._safe(item)) for item in risks)
            lines.append("")
        return lines

    @staticmethod
    def _single_line(value: str) -> str:
        return MarkdownReportExporter._safe(" ".join(value.split()))

    @staticmethod
    def _safe(value: Any) -> str:
        return (
            str(value)
            .replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
        )
