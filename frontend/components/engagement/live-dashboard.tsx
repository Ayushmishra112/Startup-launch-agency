"use client";

import { useEffect, useState } from "react";
import Link from "next/link";

import { DashboardShell } from "@/components/engagement/dashboard-shell";
import {
  cancelEngagement,
  getEngagement,
  retryEngagement,
} from "@/features/engagement/api";
import { connectToEngagementEvents } from "@/features/engagement/event-stream";
import { useEngagementStore } from "@/features/engagement/store";

export function LiveDashboard({ engagementId }: { engagementId: string }) {
  const [loadError, setLoadError] = useState<string | null>(null);
  const [actionPending, setActionPending] = useState(false);
  const [streamGeneration, setStreamGeneration] = useState(0);
  const state = useEngagementStore((store) => store.state);
  const hydrate = useEngagementStore((store) => store.hydrate);
  const applyEvent = useEngagementStore((store) => store.applyEvent);
  const setConnection = useEngagementStore((store) => store.setConnection);
  const setError = useEngagementStore((store) => store.setError);
  const reset = useEngagementStore((store) => store.reset);

  useEffect(() => {
    let disconnect: (() => void) | undefined;
    let cancelled = false;
    reset();
    setLoadError(null);

    async function loadAndConnect() {
      try {
        const snapshot = await getEngagement(engagementId);
        if (cancelled) return;
        disconnect?.();
        hydrate(snapshot);
        if (snapshot.status !== "active") {
          setConnection("offline");
          return;
        }
        disconnect = connectToEngagementEvents(engagementId, snapshot.last_event_id, {
          onEvent: applyEvent,
          onConnection: setConnection,
          onError: (message) => setError(message || null),
          onGap: () => void loadAndConnect(),
        });
      } catch {
        if (!cancelled) setLoadError("This engagement could not be loaded.");
      }
    }

    void loadAndConnect();

    return () => {
      cancelled = true;
      disconnect?.();
      reset();
    };
  }, [engagementId, applyEvent, hydrate, reset, setConnection, setError, streamGeneration]);

  async function runAction(action: "cancel" | "retry") {
    setActionPending(true);
    setError(null);
    try {
      const snapshot =
        action === "cancel"
          ? await cancelEngagement(engagementId)
          : await retryEngagement(engagementId);
      hydrate(snapshot);
      if (action === "retry") setStreamGeneration((generation) => generation + 1);
    } catch {
      setError(`The engagement could not be ${action === "cancel" ? "cancelled" : "retried"}.`);
    } finally {
      setActionPending(false);
    }
  }

  if (loadError) {
    return (
      <main className="grid min-h-dvh place-items-center bg-canvas px-6 text-center">
        <div>
          <p className="text-sm font-medium text-ink">Engagement unavailable</p>
          <p className="mt-2 max-w-sm text-[12px] leading-5 text-muted">{loadError} Check that the agency API is available, then try again.</p>
          <Link className="mt-5 inline-flex min-h-11 items-center rounded-md bg-accent px-4 text-[11px] font-semibold text-canvas" href="/">Open a new brief</Link>
        </div>
      </main>
    );
  }

  if (!state) {
    return (
      <main className="grid min-h-dvh place-items-center bg-canvas px-6">
        <div className="text-center">
          <div className="mx-auto flex w-fit gap-1.5" aria-hidden="true">
            <span className="size-1.5 animate-signal rounded-full bg-accent" />
            <span className="size-1.5 animate-signal rounded-full bg-accent [animation-delay:180ms]" />
            <span className="size-1.5 animate-signal rounded-full bg-accent [animation-delay:360ms]" />
          </div>
          <p className="mt-4 font-mono text-[10px] uppercase tracking-[0.15em] text-muted">Opening the agency room</p>
        </div>
      </main>
    );
  }

  return (
    <DashboardShell
      actionPending={actionPending}
      onCancel={() => void runAction("cancel")}
      onRetry={() => void runAction("retry")}
      state={state}
    />
  );
}
