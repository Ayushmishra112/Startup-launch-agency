import { describe, expect, it } from "vitest";

import type { AgentRole, AgentStatus, DiscussionKind } from "../../types/engagement";
import {
  challengedAt,
  clampTurn,
  facesLeft,
  fitStage,
  initialTurn,
  isDecided,
  papersAt,
  readingDelay,
  referenceTopic,
  seatFor,
  SEATS,
  thinkingAt,
  type CouncilView,
} from "./council";

const AGENTS: AgentRole[] = ["ceo", "business-analyst", "market-research", "competitor-analysis", "product-manager", "technical-architect", "go-to-market", "reviewer"];
const SECTIONS = ["business", "market", "competition", "product", "technical", "gtm", "review"];

function view(options: {
  status?: CouncilView["engagement"]["status"];
  agents?: Partial<Record<AgentRole, AgentStatus>>;
  ready?: string[];
  turns?: Array<[AgentRole, DiscussionKind]>;
} = {}): CouncilView {
  return {
    engagement: { status: options.status ?? "active" },
    members: AGENTS.map((id) => ({ id, initials: "XX", name: id, title: id, status: options.agents?.[id] ?? "waiting", currentTask: "task" })),
    sections: SECTIONS.map((id) => ({ id, number: "01", title: id, owner: "o", status: options.ready?.includes(id) ? "ready" : "queued", summary: "s", highlights: [] })),
    events: (options.turns ?? []).map(([senderId, kind], index) => ({ id: String(index), senderId, senderName: senderId, senderTitle: "t", initials: "XX", kind, timestamp: "10:00:00", message: "m" })),
  };
}

const RUN: Array<[AgentRole, DiscussionKind]> = [
  ["ceo", "assignment"],
  ["business-analyst", "finding"],
  ["reviewer", "challenge"],
  ["go-to-market", "revision"],
  ["reviewer", "finding"],
  ["ceo", "decision"],
];

describe("seating", () => {
  it("seats every agent once, with the chair in the middle and an empty seat for the founder", () => {
    expect(SEATS.map((seat) => seat.agentId).filter(Boolean).sort()).toEqual([...AGENTS].sort());
    expect(SEATS[4].agentId).toBe("ceo");
    expect(SEATS[0].agentId).toBeNull();
    expect(seatFor("reviewer").id).toBe("rowan");
  });

  it("turns people toward whoever is speaking", () => {
    const speaker = seatFor("market-research");
    expect(facesLeft(seatFor("reviewer"), speaker)).toBe(true);
    expect(facesLeft(seatFor("competitor-analysis"), speaker)).toBe(false);
  });
});

describe("playback", () => {
  it("starts a run in progress from the first thing said, and a finished one at the end", () => {
    expect(initialTurn(view({ turns: RUN }))).toBe(0);
    expect(initialTurn(view({ turns: RUN, status: "completed" }))).toBe(5);
    expect(initialTurn(view({ turns: RUN, status: "failed" }))).toBe(5);
    expect(initialTurn(view())).toBe(0);
  });

  it("stays in range when a retry clears the discussion", () => {
    expect(clampTurn(5, view().events)).toBe(0);
    expect(clampTurn(9, view({ turns: RUN }).events)).toBe(5);
  });

  it("gives longer messages longer, within limits", () => {
    expect(readingDelay("short")).toBe(3200);
    expect(readingDelay("x".repeat(150))).toBe(5700);
    expect(readingDelay("x".repeat(2000))).toBe(9000);
  });

  it("holds the verdict until the discussion has played through", () => {
    const finished = view({ turns: RUN, status: "completed" });
    expect(isDecided(finished, 3)).toBe(false);
    expect(isDecided(finished, 5)).toBe(true);
    expect(isDecided(view({ turns: RUN }), 5)).toBe(false);
  });
});

describe("what is on the table", () => {
  const all = view({ turns: RUN, status: "completed", ready: SECTIONS });

  it("lays down a paper only once its author has delivered in the telling", () => {
    expect(papersAt(all, 1)).toEqual(["theo"]);
    expect(papersAt(all, 2)).toEqual(["theo"]);
    expect(papersAt(all, 4)).toEqual(["theo", "elena", "rowan"]);
  });

  it("shows every delivered paper at the latest turn", () => {
    expect(papersAt(all, 5)).toHaveLength(7);
    expect(papersAt(view({ ready: ["business"] }), 0)).toEqual(["theo"]);
  });

  it("points a challenge at whoever revises next", () => {
    expect(challengedAt(all, 2)).toEqual(["go-to-market"]);
    expect(challengedAt(all, 1)).toEqual([]);
  });

  it("before the revision arrives, points it at whoever is reworking", () => {
    const live = view({ turns: RUN.slice(0, 3), ready: ["market"], agents: { "market-research": "working", reviewer: "working" } });
    expect(challengedAt(live, 2)).toEqual(["market-research"]);
  });
});

describe("thinking", () => {
  it("shows who speaks next while catching up", () => {
    expect(thinkingAt(view({ turns: RUN }), 1)).toEqual(["reviewer"]);
  });

  it("shows who is working at the latest turn of a live run, apart from the speaker and the chair", () => {
    const live = view({ turns: RUN.slice(0, 2), agents: { ceo: "working", "business-analyst": "working", "market-research": "working" } });
    expect(thinkingAt(live, 1)).toEqual(["market-research"]);
  });

  it("shows nobody once a run has stopped", () => {
    expect(thinkingAt(view({ status: "cancelled", turns: RUN.slice(0, 2), agents: { "market-research": "working" } }), 1)).toEqual([]);
  });
});

describe("referenceTopic", () => {
  it("keeps the topic and hides internal ids", () => {
    expect(referenceTopic("Finding · Market research")).toBe("Market research");
    expect(referenceTopic("Decision · artifact-11")).toBeNull();
    expect(referenceTopic(undefined)).toBeNull();
  });
});

describe("fitStage", () => {
  it("shows the whole table on a desktop screen", () => {
    expect(fitStage(1440, 900, 720)).toEqual({ scale: 1, x: 0, y: 0, height: 700 });
  });

  it("shrinks to keep the table and the controls on a shorter screen", () => {
    const fit = fitStage(1440, 768, 720);
    expect(fit.height).toBeCloseTo(630, 0);
    expect(fit.x).toBeCloseTo((1440 - 1440 * fit.scale) / 2, 5);
  });

  it("pans to the speaker on a phone without leaving the room", () => {
    for (const focus of [125, 720, 1315]) {
      const { scale, x } = fitStage(390, 844, focus);
      expect(x).toBeLessThanOrEqual(0);
      expect(x).toBeGreaterThanOrEqual(390 - 1440 * scale);
      expect(focus * scale + x).toBeGreaterThan(0);
      expect(focus * scale + x).toBeLessThan(390);
    }
  });
});
