import Link from "next/link";

import type { StreamConnection } from "@/features/engagement/types";
import type { DemoEngagement } from "@/types/engagement";

const statusLabels = {
  active: "Active",
  completed: "Complete",
  failed: "Failed",
  cancelled: "Cancelled",
} as const;

export function EngagementHeader({
  actionPending,
  engagement,
  connection,
  onCancel,
  onRetry,
}: {
  actionPending: boolean;
  engagement: DemoEngagement;
  connection: StreamConnection;
  onCancel: () => void;
  onRetry: () => void;
}) {
  return (
    <header className="flex h-[68px] w-full min-w-0 items-center overflow-hidden border-b border-edge-soft bg-panel px-3 sm:px-4">
      <div className="flex min-w-0 flex-1 items-center gap-3">
        <Link
          aria-label="Launch Office home"
          className="grid size-8 shrink-0 place-items-center rounded-md bg-accent font-mono text-[10px] font-semibold text-canvas focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-accent/50"
          href="/"
        >
          LO
        </Link>
        <div className="hidden sm:block">
          <p className="text-[12px] font-medium tracking-[-0.01em] text-ink">Launch Office</p>
          <p className="font-mono text-[9px] uppercase tracking-[0.13em] text-faint">Autonomous consulting firm</p>
        </div>
        <div className="mx-1 hidden h-5 w-px bg-edge sm:block" />
        <div className="min-w-0">
          <div className="flex items-center gap-2">
            <h1 className="truncate text-[12px] font-medium text-ink sm:text-[13px]">{engagement.client}</h1>
            <span
              className={`hidden rounded border px-1.5 py-0.5 font-mono text-[8px] uppercase tracking-[0.08em] sm:inline ${
                engagement.status === "failed" || engagement.status === "cancelled"
                  ? "border-danger/20 bg-danger/[0.06] text-danger"
                  : "border-success/20 bg-success/[0.06] text-success"
              }`}
            >
              {statusLabels[engagement.status]}
            </span>
          </div>
          <p className="max-w-[68vw] truncate text-[10px] text-faint sm:max-w-xl">{engagement.idea}</p>
        </div>
      </div>
      <div className="flex shrink-0 items-center gap-2 sm:gap-4">
        <div className="hidden text-right md:block">
          <p className="font-mono text-[9px] uppercase tracking-[0.1em] text-faint">Current phase</p>
          <p className="mt-0.5 text-[10px] text-muted">{engagement.phase}</p>
        </div>
        <div className="hidden h-5 w-px bg-edge md:block" />
        <div className="hidden text-right sm:block">
          <p className="font-mono text-[9px] uppercase tracking-[0.1em] text-faint">Stream</p>
          <p className="mt-0.5 font-mono text-[10px] capitalize text-muted">{connection}</p>
        </div>
        {engagement.status === "active" ? (
          <button
            className="min-h-9 rounded-md border border-danger/25 bg-danger/[0.06] px-3 text-[10px] font-medium text-danger transition-colors hover:bg-danger/[0.12] focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-danger disabled:cursor-wait disabled:opacity-50"
            disabled={actionPending}
            onClick={onCancel}
            type="button"
          >
            Stop
          </button>
        ) : null}
        {engagement.status === "failed" || engagement.status === "cancelled" ? (
          <button
            className="min-h-9 rounded-md bg-accent px-3 text-[10px] font-semibold text-canvas transition-opacity hover:opacity-90 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-accent/50 disabled:cursor-wait disabled:opacity-50"
            disabled={actionPending}
            onClick={onRetry}
            type="button"
          >
            Retry
          </button>
        ) : null}
        <Link
          className="hidden min-h-9 items-center rounded-md border border-edge bg-white/[0.025] px-3 text-[10px] font-medium text-muted transition-colors hover:bg-white/[0.055] hover:text-ink focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-accent xl:flex"
          href="/"
        >
          New brief
        </Link>
      </div>
    </header>
  );
}
