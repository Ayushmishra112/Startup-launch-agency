import { engagementReportUrl } from "@/features/engagement/api";
import { parseVerdict } from "@/features/engagement/verdict";
import type { ReportSection } from "@/types/engagement";

export function VerdictPanel({ engagementId, review }: { engagementId: string; review?: ReportSection }) {
  const verdict = parseVerdict(review?.highlights ?? []);
  const blocks = [
    { label: "Do in the next 30 days", lines: verdict.actions },
    { label: verdict.decision ? "Decisions" : "What the review found", lines: verdict.decisions },
    { label: "Still unproven", lines: verdict.risks },
  ].filter((block) => block.lines.length);

  return (
    <section className="sign" aria-label="Verdict">
      <div>
        <h1>{verdict.decision ?? "Recommendation ready"}.</h1>
        {review ? <p className="lede">{review.summary}</p> : null}
        <div className="actions">
          <a className="btn solid" href={engagementReportUrl(engagementId)}>
            Export .md
          </a>
          {review?.confidence === undefined ? null : (
            <span>Independently reviewed, {review.confidence}% confidence in this recommendation</span>
          )}
        </div>
      </div>
      <dl>
        {blocks.map((block) => (
          <div key={block.label}>
            <dt>{block.label}</dt>
            {block.lines.map((line, index) => (
              <dd key={index}>{line}</dd>
            ))}
          </div>
        ))}
      </dl>
    </section>
  );
}
