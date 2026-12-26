"use client";

import Link from "next/link";
import { useEffect, useState } from "react";

import { CouncilStage, speakerAt } from "@/components/council/council-stage";
import { Minutes, VERB } from "@/components/council/minutes";
import { SeatPanel } from "@/components/council/seat-panel";
import { Speech } from "@/components/council/speech";
import { usePlayback } from "@/components/council/use-playback";
import { VerdictScroll } from "@/components/council/verdict-scroll";
import { AppHeader } from "@/components/engagement/app-header";
import { isDecided, SEATS, type CouncilView, type SeatId } from "@/features/engagement/council";
import type { LiveEngagementState } from "@/features/engagement/types";

const STATUS = { active: "Active", completed: "Complete", failed: "Failed", cancelled: "Cancelled" } as const;

function scrollToReport() {
  const reduced = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  document.getElementById("report")?.scrollIntoView({ behavior: reduced ? "auto" : "smooth" });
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
  const [open, setOpen] = useState<SeatId | null>(null);
  const { engagement } = state;
  const view: CouncilView = { engagement, members: state.members, events: state.events, sections: state.sections };
  const { at, playing, behind, toggle, goTo, step, restart } = usePlayback(view, open !== null);
  const decided = isDecided(view, at);
  const stopped = engagement.status === "failed" || engagement.status === "cancelled";
  const ended = decided || (stopped && !behind);
  const event = view.events[at];
  const speaker = speakerAt(view, at);
  const total = view.events.length;

  useEffect(() => {
    function onKey(key: KeyboardEvent) {
      if (key.key === "Escape") setOpen(null);
      if (key.key === "ArrowRight") step(1);
      if (key.key === "ArrowLeft") step(-1);
    }
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  });

  const overlay = open ? (
    <SeatPanel
      client={engagement.client}
      idea={engagement.idea}
      onClose={() => setOpen(null)}
      seat={SEATS.find((seat) => seat.id === open)!}
      turn={at}
      view={view}
    />
  ) : decided ? (
    <VerdictScroll
      engagementId={engagement.id}
      onRead={scrollToReport}
      review={state.sections.find((section) => section.id === "review")}
    />
  ) : speaker ? (
    <Speech
      name={event?.senderName ?? speaker.name}
      objection={event?.kind === "challenge"}
      seat={speaker}
      text={event?.message ?? (stopped ? "We stopped before anything was said. Retry to run the session again." : "Give us a moment. I am reading your brief.")}
      verb={event ? VERB[event.kind] : "chairs the table"}
    />
  ) : null;

  return (
    <>
      <AppHeader state={`${STATUS[engagement.status]}, ${state.connection}. ${engagement.phase}`}>
        {total ? <span className="count">{at + 1} of {total}</span> : null}
        <button className="ctl" disabled={at <= 0} onClick={() => step(-1)} type="button">Back</button>
        <button className="ctl" disabled={!behind} onClick={toggle} type="button">{playing ? "Pause" : "Play"}</button>
        <button className="ctl" disabled={!behind} onClick={() => step(1)} type="button">Next</button>
        {engagement.status === "completed" && behind ? (
          <button className="ctl" onClick={() => goTo(total - 1)} type="button">Skip to verdict</button>
        ) : null}
        {engagement.status === "active" ? (
          <button className="ctl" disabled={actionPending} onClick={onCancel} type="button">Stop</button>
        ) : null}
        {stopped ? (
          <button
            className="ctl strong"
            disabled={actionPending}
            onClick={() => {
              setOpen(null);
              restart();
              onRetry();
            }}
            type="button"
          >
            Retry
          </button>
        ) : null}
        <Link className="ctl" href="/">New brief</Link>
      </AppHeader>
      {state.error ? <p className="notice" role="alert">{state.error}</p> : null}
      <main className="council">
        <CouncilStage onSelect={setOpen} open={open} turn={at} view={view}>
          {overlay}
        </CouncilStage>
        <div className="speechcard">{overlay}</div>
        <footer className="dock">
          <button className="idea" onClick={() => setOpen("you")} type="button">
            <b>{engagement.client}</b>
            <span>{engagement.idea}</span>
          </button>
          <div className="ticks" role="group" aria-label="Turns in the discussion">
            {view.events.map((item, index) => (
              <button
                aria-current={index === at ? "step" : undefined}
                aria-label={`Turn ${index + 1}, ${item.senderName}`}
                className={`${index < at ? "past" : index === at ? "at" : ""} ${item.kind === "challenge" ? "challenge" : ""}`}
                key={item.id}
                onClick={() => {
                  setOpen(null);
                  goTo(index);
                }}
                type="button"
              />
            ))}
          </div>
        </footer>
        {total ? (
          <Minutes
            events={view.events.slice(0, at + 1)}
            sections={ended ? view.sections.filter((section) => section.status !== "queued") : []}
          />
        ) : null}
      </main>
    </>
  );
}
