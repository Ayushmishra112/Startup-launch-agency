"use client";

import { useEffect, useState } from "react";

import { clampTurn, initialTurn, readingDelay, type CouncilView } from "@/features/engagement/council";

/** Walks through the discussion at reading pace, however fast it arrives. */
export function usePlayback(view: CouncilView, held: boolean) {
  const [turn, setTurn] = useState(() => initialTurn(view));
  const [playing, setPlaying] = useState(true);
  const at = clampTurn(turn, view.events);
  const behind = at < view.events.length - 1;
  const message = view.events[at]?.message;

  // Keyed on what is being read, not on the list: new arrivals must not restart the clock.
  useEffect(() => {
    if (!playing || held || !behind || message === undefined) return;
    const timer = setTimeout(() => setTurn(at + 1), readingDelay(message));
    return () => clearTimeout(timer);
  }, [at, behind, held, message, playing]);

  return {
    at,
    playing,
    behind,
    toggle: () => setPlaying((value) => !value),
    /** Going back to a turn pauses there; going to the latest one follows the run again. */
    goTo: (next: number) => {
      setTurn(next);
      setPlaying(next >= view.events.length - 1);
    },
    step: (by: number) => {
      setTurn(clampTurn(at + by, view.events));
      if (by < 0) setPlaying(false);
    },
    restart: () => {
      setTurn(0);
      setPlaying(true);
    },
  };
}
