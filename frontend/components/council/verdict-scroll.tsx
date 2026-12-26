import { engagementReportUrl } from "@/features/engagement/api";
import { parseVerdict } from "@/features/engagement/verdict";
import type { ReportSection } from "@/types/engagement";

export function VerdictScroll({ engagementId, review, onRead }: { engagementId: string; review?: ReportSection; onRead: () => void }) {
  const verdict = parseVerdict(review?.highlights ?? []);
  const blocks = [
    { label: "Next 30 days", lines: verdict.actions },
    { label: verdict.decision ? "The council agreed" : "What the review found", lines: verdict.decisions },
    { label: "Still unproven", lines: verdict.risks },
  ].filter((block) => block.lines.length);

  return (
    <section className="verdict" aria-label="Verdict">
      <h1>{verdict.decision ?? "Recommendation ready"}</h1>
      {review ? <p>{review.summary}</p> : null}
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
      <div className="row">
        <a className="solid" href={engagementReportUrl(engagementId)}>Export .md</a>
        <button className="linklike" onClick={onRead} type="button">Read the full report</button>
      </div>
      {review?.confidence === undefined ? null : (
        <small>Independently reviewed, {review.confidence}% confidence in this recommendation</small>
      )}
    </section>
  );
}
