"use client";

import { useEffect, useState } from "react";
import Link from "next/link";

import { AppHeader } from "@/components/engagement/app-header";
import { Workspace } from "@/components/engagement/workspace";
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
      <>
        <AppHeader />
        <main className="center">
          <h1>Engagement unavailable</h1>
          <p>{loadError} Check that the agency API is running, then reload.</p>
          <Link className="btn solid" href="/">Open a new brief</Link>
        </main>
      </>
    );
  }

  if (!state) {
    return (
      <>
        <AppHeader />
        <main className="center">
          <p role="status">Opening the engagement…</p>
        </main>
      </>
    );
  }

  return (
    <Workspace
      actionPending={actionPending}
      key={engagementId}
      onCancel={() => void runAction("cancel")}
      onRetry={() => void runAction("retry")}
      state={state}
    />
  );
}
