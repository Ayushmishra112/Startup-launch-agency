import type { ReportSection as ReportSectionModel, ReportSectionStatus } from "@/types/engagement";

const statusStyles: Record<ReportSectionStatus, { label: string; dot: string; text: string }> = {
  queued: { label: "Queued", dot: "bg-faint", text: "text-faint" },
  drafting: { label: "Drafting", dot: "bg-working animate-signal", text: "text-working" },
  ready: { label: "Ready", dot: "bg-success", text: "text-success" },
  review: { label: "Review", dot: "bg-warning", text: "text-warning" },
};

export function ReportSection({ section }: { section: ReportSectionModel }) {
  const status = statusStyles[section.status];
  const isQueued = section.status === "queued";

  return (
    <details
      className={`group border-b border-edge-soft px-4 py-4 ${isQueued ? "opacity-80" : ""}`}
      open={section.status === "drafting"}
    >
      <summary className="list-none cursor-pointer focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-accent">
        <div className="flex items-start gap-3">
          <span className="pt-0.5 font-mono text-[9px] text-faint">{section.number}</span>
          <div className="min-w-0 flex-1">
            <div className="flex items-start justify-between gap-3">
              <h3 className="text-[13px] font-medium tracking-[-0.01em] text-ink">{section.title}</h3>
              <div className="flex shrink-0 items-center gap-1.5">
                <span className={`size-1.5 rounded-full ${status.dot}`} />
                <span className={`font-mono text-[9px] uppercase tracking-[0.08em] ${status.text}`}>{status.label}</span>
                <span className="ml-1 text-xs leading-none text-faint transition-transform group-open:rotate-45" aria-hidden="true">+</span>
              </div>
            </div>
            <p className="mt-1 text-[10px] text-faint">{section.owner}{section.updatedAt ? ` · ${section.updatedAt}` : ""}</p>
            <p className="mt-2.5 text-[12px] leading-5 text-muted">{section.summary}</p>
          </div>
        </div>
      </summary>
      {section.highlights.length ? (
        <div className="ml-6 mt-3 rounded-md border border-edge-soft bg-black/15 p-3">
          <ul className="space-y-2">
            {section.highlights.map((highlight) => (
              <li className="flex gap-2 text-[11px] leading-4 text-[#b7beb4]" key={highlight}>
                <span className="mt-1.5 size-1 shrink-0 rounded-full bg-accent/70" />
                {highlight}
              </li>
            ))}
          </ul>
          {section.confidence ? (
            <div className="mt-3 flex items-center gap-2 border-t border-edge-soft pt-2.5">
              <span className="font-mono text-[9px] uppercase tracking-[0.08em] text-faint">Confidence</span>
              <div className="h-1 flex-1 overflow-hidden rounded-full bg-white/[0.05]">
                <div className="h-full rounded-full bg-success/70" style={{ width: `${section.confidence}%` }} />
              </div>
              <span className="font-mono text-[9px] tabular-nums text-muted">{section.confidence}%</span>
            </div>
          ) : null}
        </div>
      ) : null}
    </details>
  );
}
