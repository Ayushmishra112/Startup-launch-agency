import { DiscussionEvent } from "@/components/discussion/discussion-event";
import type { DiscussionEvent as DiscussionEventModel } from "@/types/engagement";
import type { EngagementStatus, StreamConnection } from "@/features/engagement/types";

const connectionLabels: Record<StreamConnection, string> = {
  connecting: "Connecting",
  live: "Live engagement",
  reconnecting: "Reconnecting",
  offline: "Offline",
};

export function DiscussionFeed({
  activity,
  connection,
  events,
  status,
}: {
  activity: string;
  connection: StreamConnection;
  events: DiscussionEventModel[];
  status: EngagementStatus;
}) {
  const isLive = connection === "live";
  const challengeCount = events.filter((event) => event.kind === "challenge").length;
  const revisionCount = events.filter((event) => event.kind === "revision").length;

  return (
    <section className="flex h-full min-h-0 min-w-0 flex-col overflow-hidden bg-canvas" aria-label="Live agency discussion">
      <div className="flex items-center justify-between border-b border-edge-soft px-4 py-3 sm:px-6">
        <div>
          <div className="flex items-center gap-2">
            <span className="relative flex size-2">
              {isLive ? <span className="absolute inline-flex size-full animate-ping rounded-full bg-success opacity-30" /> : null}
              <span className={`relative inline-flex size-2 rounded-full ${isLive ? "bg-success" : connection === "reconnecting" ? "bg-warning" : "bg-faint"}`} />
            </span>
            <p className={`font-mono text-[9px] uppercase tracking-[0.16em] ${isLive ? "text-success" : "text-muted"}`}>
              {status === "completed" ? "Engagement complete" : connectionLabels[connection]}
            </p>
          </div>
          <h2 className="mt-1 text-sm font-medium text-ink">Agency room</h2>
        </div>
        <div className="text-right">
          <p className="font-mono text-[9px] uppercase tracking-[0.1em] text-faint">{events.length} updates</p>
          {challengeCount || revisionCount ? (
            <p className="mt-1 font-mono text-[9px] uppercase tracking-[0.08em] text-warning">
              {challengeCount} challenge · {revisionCount} revision
            </p>
          ) : null}
        </div>
      </div>
      <div className="min-h-0 flex-1 overflow-y-auto">
        {events.length ? (
          <div className="mx-auto max-w-3xl divide-y divide-edge-soft">
            {events.map((event) => (
              <DiscussionEvent event={event} key={event.id} />
            ))}
          </div>
        ) : (
          <div className="grid h-full place-items-center px-8 text-center">
            <div>
              <div className="mx-auto flex w-fit gap-1" aria-hidden="true">
                <span className="size-1 animate-signal rounded-full bg-working" />
                <span className="size-1 animate-signal rounded-full bg-working [animation-delay:180ms]" />
                <span className="size-1 animate-signal rounded-full bg-working [animation-delay:360ms]" />
              </div>
              <p className="mt-4 text-[12px] text-muted">The CEO is reviewing the brief and preparing assignments.</p>
            </div>
          </div>
        )}
      </div>
      <div className="border-t border-edge-soft bg-panel/80 px-4 py-3 backdrop-blur-sm sm:px-6">
        <div className="mx-auto flex max-w-3xl items-center gap-3 rounded-lg border border-edge bg-white/[0.018] px-3 py-2.5">
          <div className="flex gap-1" aria-hidden="true">
            <span className={`size-1 rounded-full ${status === "completed" ? "bg-success" : "animate-signal bg-working"}`} />
            <span className={`size-1 rounded-full ${status === "completed" ? "bg-success" : "animate-signal bg-working [animation-delay:180ms]"}`} />
            <span className={`size-1 rounded-full ${status === "completed" ? "bg-success" : "animate-signal bg-working [animation-delay:360ms]"}`} />
          </div>
          <p className="text-[11px] text-muted">{activity}</p>
        </div>
      </div>
    </section>
  );
}
