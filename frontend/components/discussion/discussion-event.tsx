import type { DiscussionEvent as DiscussionEventModel, DiscussionKind } from "@/types/engagement";

const kindLabels: Record<DiscussionKind, string> = {
  assignment: "Assignment",
  finding: "Finding",
  challenge: "Challenge",
  decision: "Decision",
  revision: "Direction",
};

const kindStyles: Record<DiscussionKind, string> = {
  assignment: "border-accent/25 bg-accent-soft text-accent",
  finding: "border-edge bg-white/[0.035] text-muted",
  challenge: "border-warning/25 bg-warning/[0.07] text-warning",
  decision: "border-success/25 bg-success/[0.07] text-success",
  revision: "border-working/25 bg-working/[0.07] text-working",
};

export function DiscussionEvent({ event }: { event: DiscussionEventModel }) {
  const isCeo = event.senderId === "ceo";

  return (
    <article className="group relative grid w-full min-w-0 grid-cols-[36px_minmax(0,1fr)] gap-3 overflow-hidden px-4 py-4 sm:px-6">
      <div className="absolute bottom-0 left-[33px] top-0 w-px bg-edge-soft sm:left-[41px]" aria-hidden="true" />
      <div
        className={`relative z-10 grid size-9 place-items-center rounded-lg border font-mono text-[10px] font-medium ${
          isCeo ? "border-accent/30 bg-accent text-canvas" : "border-edge bg-raised text-muted"
        }`}
        aria-hidden="true"
      >
        {event.initials}
      </div>
      <div className="min-w-0 pb-1">
        <div className="flex flex-wrap items-center gap-x-2 gap-y-1">
          <h3 className="text-[13px] font-medium text-ink">{event.senderName}</h3>
          <span className="text-[11px] text-muted">{event.senderTitle}</span>
          <time className="ml-auto font-mono text-[10px] tabular-nums text-muted">{event.timestamp}</time>
        </div>
        <p className="mt-2 max-w-full break-words text-[14px] leading-6 text-[#cbd0c8] [overflow-wrap:anywhere] sm:max-w-2xl sm:text-[13px]">{event.message}</p>
        <div className="mt-3 flex flex-wrap items-center gap-2">
          <span className={`rounded border px-1.5 py-0.5 font-mono text-[9px] uppercase tracking-[0.08em] ${kindStyles[event.kind]}`}>
            {kindLabels[event.kind]}
          </span>
          {event.reference ? <span className="text-[11px] text-faint sm:text-[10px]">{event.reference}</span> : null}
        </div>
      </div>
    </article>
  );
}
