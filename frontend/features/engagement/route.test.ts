import { describe, expect, it } from "vitest";

import type { AgentStatus, DiscussionKind } from "../../types/engagement";
import { activityLine, edgeState, followStop, returnTargets, STOPS, stopState, type RouteView } from "./route";

const AGENTS = ["ceo", "business-analyst", "market-research", "competitor-analysis", "product-manager", "technical-architect", "go-to-market", "reviewer"] as const;
const SECTIONS = ["business", "market", "competition", "product", "technical", "gtm", "review"];

function view(options: {
  status?: RouteView["engagement"]["status"];
  phase?: string;
  agents?: Partial<Record<(typeof AGENTS)[number], AgentStatus>>;
  ready?: string[];
  messages?: Array<[(typeof AGENTS)[number], DiscussionKind]>;
} = {}): RouteView {
  return {
    engagement: { status: options.status ?? "active", phase: options.phase ?? "Business framing" },
    members: AGENTS.map((id) => ({ id, initials: "XX", name: `Name ${id}`, title: id, status: options.agents?.[id] ?? "waiting", currentTask: "task" })),
    sections: SECTIONS.map((id) => ({ id, number: "01", title: id, owner: "o", status: options.ready?.includes(id) ? "ready" : "queued", summary: "s", highlights: [] })),
    events: (options.messages ?? []).map(([senderId, kind], index) => ({ id: String(index), senderId, senderName: "n", senderTitle: "t", initials: "XX", kind, timestamp: "10:00:00", message: "m" })),
  };
}

describe("stopState", () => {
  it("marks the brief as in progress until the first assignment is posted", () => {
    expect(stopState("brief", view())).toBe("working");
    expect(stopState("brief", view({ messages: [["ceo", "assignment"]] }))).toBe("completed");
  });

  it("follows the agent for a specialist stop", () => {
    expect(stopState("market", view({ agents: { "market-research": "working" } }))).toBe("working");
  });

  it("starts the verdict only at executive synthesis and finishes it on completion", () => {
    expect(stopState("verdict", view({ agents: { ceo: "working" } }))).toBe("waiting");
    expect(stopState("verdict", view({ phase: "Executive synthesis" }))).toBe("working");
    expect(stopState("verdict", view({ status: "completed" }))).toBe("completed");
  });
});

describe("edgeState", () => {
  it("animates the way into a working stop only while the run is active", () => {
    const running = { agents: { "market-research": "working" as const }, ready: ["business"] };
    expect(edgeState("business", "market", view(running))).toBe("live");
    expect(edgeState("business", "market", view({ ...running, status: "cancelled" }))).toBe("idle");
  });

  it("keeps later edges drawn while an earlier stop is being revised", () => {
    const revising = view({ agents: { "product-manager": "working", "technical-architect": "completed" }, ready: ["product", "technical"] });
    expect(edgeState("product", "technical", revising)).toBe("done");
  });
});

describe("returnTargets", () => {
  it("is empty on a first pass", () => {
    expect(returnTargets(view({ agents: { "market-research": "working" } }))).toEqual([]);
  });

  it("names any specialist that was sent back, during and after the revision", () => {
    expect(returnTargets(view({ agents: { "market-research": "working" }, ready: ["market"] }))).toEqual(["market"]);
    expect(returnTargets(view({ messages: [["go-to-market", "revision"], ["technical-architect", "revision"]] }))).toEqual(["technical", "gtm"]);
  });
});

describe("followStop and activityLine", () => {
  it("follows the specialist being revised rather than the waiting reviewer", () => {
    const state = view({ agents: { reviewer: "working", "product-manager": "working" }, ready: ["product"] });
    expect(followStop(state)).toBe("product");
    expect(activityLine(state)).toBe("Name product-manager is working on MVP definition");
  });

  it("lands on the stop that broke when a run fails, and says so", () => {
    const state = view({ status: "failed", agents: { "market-research": "error" }, ready: ["business"] });
    expect(followStop(state)).toBe("market");
    expect(activityLine(state)).toBe("The run failed before the report was finished. You can retry.");
  });

  it("describes a stopped and a finished run", () => {
    expect(activityLine(view({ status: "cancelled" }))).toBe("Stopped. You can retry.");
    expect(activityLine(view({ status: "completed" }))).toBe("The final recommendation is ready");
  });
});

describe("STOPS", () => {
  it("covers every report section once", () => {
    expect(STOPS.flatMap((stop) => (stop.sectionId ? [stop.sectionId] : []))).toEqual(SECTIONS);
  });
});
