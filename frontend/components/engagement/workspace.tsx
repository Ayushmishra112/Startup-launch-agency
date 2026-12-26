"use client";

import Link from "next/link";
import { useEffect, useRef, useState } from "react";

import { DiscussionList } from "@/components/discussion/discussion-list";
import { AppHeader } from "@/components/engagement/app-header";
import { FullReport } from "@/components/report/full-report";
import { VerdictPanel } from "@/components/report/verdict-panel";
import { RouteMap } from "@/components/route/route-map";
import { StopDocument } from "@/components/route/stop-document";
import { followStop, type RouteView, type StopId } from "@/features/engagement/route";
import type { LiveEngagementState } from "@/features/engagement/types";

const STATUS = { active: "Active", completed: "Complete", failed: "Failed", cancelled: "Cancelled" } as const;
const LONG_IDEA = 180;

function scrollTarget(target: Element | null) {
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  target?.scrollIntoView({ behavior: reduced ? "auto" : "smooth" });
}

export function Workspace({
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
  const [picked, setPicked] = useState<StopId | null>(null);
  const [showAll, setShowAll] = useState(false);
  const documentRef = useRef<HTMLDivElement>(null);
  const { engagement } = state;
  const view: RouteView = { engagement, members: state.members, events: state.events, sections: state.sections };
  const completed = engagement.status === "completed";
  const stopped = engagement.status === "failed" || engagement.status === "cancelled";
  const selected = picked ?? followStop(view);
  const long = engagement.idea.length > LONG_IDEA;
  const previousStatus = useRef(engagement.status);
  const Heading = completed ? "p" : "h1";

  // A run that finishes while you watch jumps to its answer.
  useEffect(() => {
    if (previousStatus.current === "active" && completed) window.scrollTo(0, 0);
    previousStatus.current = engagement.status;
  }, [completed, engagement.status]);

  function select(id: StopId) {
    if (completed) {
      const section = document.getElementById(`r-${id}`);
      if (section) scrollTarget(section);
      else window.scrollTo(0, 0);
      return;
    }
    setPicked(id);
    if (window.matchMedia("(max-width: 1099px)").matches) scrollTarget(documentRef.current);
  }

  const brief = (
    <div className="idea">
      <div>
        <p className="client">{engagement.client}</p>
        {/* Once finished, the verdict is the headline and the brief steps back. */}
        <Heading className={long && !showAll ? "clamped" : undefined}>{engagement.idea}</Heading>
        {long ? (
          <button className="textlink" onClick={() => setShowAll(!showAll)} type="button">
            {showAll ? "Show less" : "Show the full brief"}
          </button>
        ) : null}
      </div>
      <p className="progress">
        <b>
          {engagement.completedSections} of {engagement.totalSections} sections ready
        </b>
        {engagement.phase}
      </p>
    </div>
  );

  return (
    <>
      <AppHeader state={`${STATUS[engagement.status]}, ${state.connection}`}>
        {engagement.status === "active" ? (
          <button className="btn" disabled={actionPending} onClick={onCancel} type="button">
            Stop
          </button>
        ) : null}
        {stopped ? (
          <button className="btn solid" disabled={actionPending} onClick={onRetry} type="button">
            Retry
          </button>
        ) : null}
        <Link className="btn" href="/">
          New brief
        </Link>
      </AppHeader>
      {state.error ? <p className="notice" role="alert">{state.error}</p> : null}
      <main className="wrap">
        {brief}
        {completed ? (
          <VerdictPanel engagementId={engagement.id} review={state.sections.find((section) => section.id === "review")} />
        ) : null}
        <RouteMap onSelect={select} selected={completed ? null : selected} view={view} />
        <div className="below">
          {completed ? (
            <FullReport sections={state.sections} />
          ) : (
            <div ref={documentRef}>
              <StopDocument
                id={selected}
                idea={engagement.idea}
                onFollow={() => setPicked(null)}
                onSelect={select}
                picked={picked !== null}
                view={view}
              />
            </div>
          )}
          <DiscussionList view={view} />
        </div>
      </main>
    </>
  );
}
