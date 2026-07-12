import { AgentCard } from "@/components/agency/agent-card";
import type { AgencyMember } from "@/types/engagement";

export function AgencyRoster({ members }: { members: AgencyMember[] }) {
  const engagedCount = members.filter((member) => member.status === "working" || member.status === "completed").length;
  const complete = members.every((member) => member.status === "completed");

  return (
    <aside className="flex h-full min-h-0 flex-col bg-panel" aria-label="Agency members">
      <div className="border-b border-edge-soft px-4 py-3.5">
        <div className="flex items-center justify-between">
          <div>
            <p className="font-mono text-[9px] uppercase tracking-[0.16em] text-faint">Agency roster</p>
            <h2 className="mt-1 text-sm font-medium text-ink">Engagement team</h2>
          </div>
          <div className="rounded-full border border-edge px-2 py-1 font-mono text-[9px] text-muted">
            {complete ? `${members.length}/${members.length} complete` : `${engagedCount}/${members.length} engaged`}
          </div>
        </div>
      </div>
      <div className="min-h-0 flex-1 space-y-2 overflow-y-auto p-2.5">
        {members.map((member) => (
          <AgentCard key={member.id} member={member} />
        ))}
      </div>
      <div className="border-t border-edge-soft px-4 py-3">
        <div className="flex items-center gap-2 text-[10px] text-faint">
          <span className={`size-1.5 rounded-full bg-success ${complete ? "" : "animate-signal"}`} />
          {complete ? "Engagement delivered" : "Agency operating normally"}
        </div>
      </div>
    </aside>
  );
}
