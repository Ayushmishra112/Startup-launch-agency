import { create } from "zustand";

import { hydrateSnapshot, reduceAgencyEvent } from "./event-reducer";
import type { AgencyEvent, EngagementSnapshotDto, LiveEngagementState, StreamConnection } from "./types";

interface EngagementStore {
  state: LiveEngagementState | null;
  hydrate: (snapshot: EngagementSnapshotDto) => void;
  applyEvent: (event: AgencyEvent) => void;
  setConnection: (connection: StreamConnection) => void;
  setError: (error: string | null) => void;
  reset: () => void;
}

export const useEngagementStore = create<EngagementStore>((set) => ({
  state: null,
  hydrate: (snapshot) => set({ state: hydrateSnapshot(snapshot) }),
  applyEvent: (event) =>
    set((store) => ({
      state: store.state ? reduceAgencyEvent(store.state, event) : null,
    })),
  setConnection: (connection) =>
    set((store) => ({
      state: store.state ? { ...store.state, connection } : null,
    })),
  setError: (error) =>
    set((store) => ({
      state: store.state ? { ...store.state, error } : null,
    })),
  reset: () => set({ state: null }),
}));
