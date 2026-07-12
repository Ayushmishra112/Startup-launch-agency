import type { AgencyMember, AgentStatus } from "@/types/engagement";

const statusStyles: Record<AgentStatus, { label: string; dot: string; text: string }> = {
  waiting: { label: "Waiting", dot: "bg-faint", text: "text-faint" },
  working: { label: "Working", dot: "bg-working shadow-[0_0_10px_rgba(128,173,255,0.6)]", text: "text-working" },
  completed: { label: "Completed", dot: "bg-success", text: "text-success" },
  error: { label: "Error", dot: "bg-danger", text: "text-danger" },
};

export function AgentCard({ member }: { member: AgencyMember }) {
  const status = statusStyles[member.status];
  const isCeo = member.id === "ceo";

  return (
    <article
      className={`group rounded-lg border px-3 py-3 transition-colors ${
        member.status === "working"
          ? "border-working/20 bg-working/[0.045]"
          : "border-edge-soft bg-white/[0.018] hover:bg-white/[0.032]"
      }`}
    >
      <div className="flex items-start gap-2.5">
        <div
          className={`grid size-8 shrink-0 place-items-center rounded-md border font-mono text-[10px] font-medium ${
            isCeo ? "border-accent/25 bg-accent text-canvas" : "border-edge bg-raised text-muted"
          }`}
          aria-hidden="true"
        >
          {member.initials}
        </div>
        <div className="min-w-0 flex-1">
          <div className="flex items-center justify-between gap-2">
            <h3 className="truncate text-[13px] font-medium tracking-[-0.01em] text-ink">{member.name}</h3>
            {member.confidence ? (
              <span
                className="font-mono text-[9px] tabular-nums text-faint"
                title="Agent confidence in its latest artifact"
              >
                Conf. {member.confidence}%
              </span>
            ) : null}
          </div>
          <p className="mt-0.5 truncate text-[11px] text-muted">{member.title}</p>
        </div>
      </div>
      <div className="mt-3 flex items-start gap-2 border-t border-edge-soft pt-2.5">
        <span className={`mt-1 size-1.5 shrink-0 rounded-full ${status.dot} ${member.status === "working" ? "animate-signal" : ""}`} />
        <span className={`mt-0.5 shrink-0 text-[9px] font-medium uppercase tracking-[0.07em] ${status.text}`}>{status.label}</span>
        <span className="min-w-0 flex-1 text-[10px] leading-4 text-faint">· {member.currentTask}</span>
      </div>
    </article>
  );
}
