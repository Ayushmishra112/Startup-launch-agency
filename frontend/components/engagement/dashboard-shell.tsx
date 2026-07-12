"use client";

import { useState } from "react";

import { AgencyRoster } from "@/components/agency/agency-roster";
import { DiscussionFeed } from "@/components/discussion/discussion-feed";
import { EngagementHeader } from "@/components/engagement/engagement-header";
import { LiveReport } from "@/components/report/live-report";
import type { LiveEngagementState } from "@/features/engagement/types";

type MobileView = "team" | "room" | "report";

const mobileViews: Array<{ id: MobileView; label: string }> = [
  { id: "team", label: "Team" },
  { id: "room", label: "Live room" },
  { id: "report", label: "Report" },
];

export function DashboardShell({
  actionPending,
  onCancel,
  onRetry,
  state,
}: {
  actionPending: boolean;
  onCancel: () => void;
  onRetry: () => void;
  state: LiveEngagementState;
}) {
  const [mobileView, setMobileView] = useState<MobileView>("room");
  const workingMember =
    state.members.find((member) => member.status === "working" && member.id !== "ceo") ??
    state.members.find((member) => member.status === "working");
  const activity =
    state.engagement.status === "completed"
      ? "The final recommendation is ready"
      : state.engagement.status === "cancelled"
        ? "The engagement was cancelled and can be retried"
        : state.engagement.status === "failed"
          ? "Execution stopped before the report was completed"
          : workingMember
            ? `${workingMember.name} is ${workingMember.currentTask.toLowerCase()}`
            : "The agency is preparing the next assignment";

  return (
    <main className="flex h-dvh w-full min-w-0 max-w-full flex-col overflow-hidden bg-canvas">
      <EngagementHeader
        actionPending={actionPending}
        connection={state.connection}
        engagement={state.engagement}
        onCancel={onCancel}
        onRetry={onRetry}
      />

      <nav className="grid h-12 w-full shrink-0 grid-cols-3 border-b border-edge-soft bg-panel p-1 lg:hidden" aria-label="Dashboard views">
        {mobileViews.map((view) => (
          <button
            className={`rounded-md text-[11px] font-medium transition-colors focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-accent ${
              mobileView === view.id ? "bg-white/[0.065] text-ink" : "text-faint hover:text-muted"
            }`}
            aria-current={mobileView === view.id ? "page" : undefined}
            key={view.id}
            onClick={() => setMobileView(view.id)}
            type="button"
          >
            {view.label}
          </button>
        ))}
      </nav>

      {state.error ? (
        <div className="border-b border-warning/20 bg-warning/[0.06] px-4 py-2 text-center text-[10px] text-warning">
          {state.error}
        </div>
      ) : null}

      <div className="hidden min-h-0 flex-1 grid-cols-[272px_minmax(460px,1fr)_368px] divide-x divide-edge-soft lg:grid">
        <AgencyRoster members={state.members} />
        <DiscussionFeed
          activity={activity}
          connection={state.connection}
          events={state.events}
          status={state.engagement.status}
        />
        <LiveReport engagement={state.engagement} sections={state.sections} />
      </div>

      <div className="min-h-0 min-w-0 flex-1 overflow-hidden lg:hidden">
        {mobileView === "team" ? <AgencyRoster members={state.members} /> : null}
        {mobileView === "room" ? (
          <DiscussionFeed
            activity={activity}
            connection={state.connection}
            events={state.events}
            status={state.engagement.status}
          />
        ) : null}
        {mobileView === "report" ? (
          <LiveReport engagement={state.engagement} sections={state.sections} />
        ) : null}
      </div>
    </main>
  );
}
