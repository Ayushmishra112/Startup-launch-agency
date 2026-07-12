import { ReportSection } from "@/components/report/report-section";
import { engagementReportUrl } from "@/features/engagement/api";
import type { DemoEngagement, ReportSection as ReportSectionModel } from "@/types/engagement";

export function LiveReport({ engagement, sections }: { engagement: DemoEngagement; sections: ReportSectionModel[] }) {
  const progress = Math.round((engagement.completedSections / engagement.totalSections) * 100);

  return (
    <aside className="flex h-full min-h-0 flex-col bg-panel" aria-label="Live startup report">
      <div className="border-b border-edge-soft px-4 py-3.5">
        <div className="flex items-start justify-between gap-3">
          <div>
            <p className="font-mono text-[9px] uppercase tracking-[0.16em] text-faint">Live deliverable</p>
            <h2 className="mt-1 text-sm font-medium text-ink">Startup recommendation</h2>
          </div>
          {engagement.status === "completed" ? (
            <a
              className="inline-flex min-h-9 items-center rounded-md bg-accent px-3 text-[10px] font-semibold text-canvas transition-opacity hover:opacity-90 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-accent/50"
              href={engagementReportUrl(engagement.id)}
            >
              Export .md
            </a>
          ) : (
            <span className="rounded-md border border-edge bg-white/[0.02] px-2.5 py-1.5 text-[10px] text-faint">
              Export after review
            </span>
          )}
        </div>
        <div className="mt-3 flex items-center gap-3">
          <div className="h-1 flex-1 overflow-hidden rounded-full bg-white/[0.06]">
            <div className="h-full rounded-full bg-accent transition-[width]" style={{ width: `${progress}%` }} />
          </div>
          <span className="font-mono text-[9px] tabular-nums text-muted">
            {engagement.completedSections}/{engagement.totalSections} sections
          </span>
        </div>
        {engagement.status === "completed" ? (
          <p className="mt-2 font-mono text-[9px] uppercase tracking-[0.08em] text-success">
            Independent review complete
          </p>
        ) : null}
      </div>
      <div className="min-h-0 flex-1 overflow-y-auto">
        {sections.map((section) => (
          <ReportSection key={section.id} section={section} />
        ))}
      </div>
      <div className="border-t border-edge-soft px-4 py-3">
        <p className="text-[10px] leading-4 text-faint">
          Sections update from validated artifacts. Export includes the final CEO recommendation and review-backed report.
        </p>
      </div>
    </aside>
  );
}
