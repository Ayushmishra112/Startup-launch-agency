import { describe, expect, it } from "vitest";

import type { AgentStatus, DiscussionKind } from "../../types/engagement";
import { activityLine, edgeState, followStop, referenceTopic, returnTargets, STOPS, stopState, stopStatus, waitingNote, type RouteView } from "./route";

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

describe("stopState after an interrupted summary", () => {
  it("marks the verdict as broken when the run ends after the final review", () => {
    expect(stopState("verdict", view({ status: "cancelled", ready: ["review"] }))).toBe("error");
    expect(stopState("verdict", view({ status: "failed", ready: ["review"] }))).toBe("error");
    expect(stopState("verdict", view({ status: "cancelled", ready: ["business"] }))).toBe("waiting");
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

  it("ignores the moment between a section arriving and its agent being marked done", () => {
    expect(returnTargets(view({ agents: { "business-analyst": "working" }, ready: ["business"] }))).toEqual([]);
  });

  it("names any specialist that was sent back, during and after the revision", () => {
    expect(returnTargets(view({ agents: { "market-research": "working" }, ready: ["market"], messages: [["reviewer", "challenge"]] }))).toEqual(["market"]);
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

describe("stopStatus", () => {
  it("shows the agent's own confidence, not the confidence of the section", () => {
    const state = view({ agents: { reviewer: "completed" }, ready: ["review"] });
    state.members.find((member) => member.id === "reviewer")!.confidence = 88;
    state.sections.find((section) => section.id === "review")!.confidence = 86;
    expect(stopStatus("review", state)).toBe("88% confidence");
  });

  it("leaves the brief as done and names a stopped or failed stop", () => {
    const state = view({ status: "cancelled", agents: { "market-research": "error" }, messages: [["ceo", "assignment"]] });
    state.members[0].confidence = 86;
    expect(stopStatus("brief", state)).toBe("Done");
    expect(stopStatus("market", state)).toBe("Stopped");
    expect(stopStatus("market", view({ status: "failed", agents: { "market-research": "error" } }))).toBe("Failed");
  });
});

describe("zero confidence", () => {
  it("is shown rather than treated as missing", () => {
    const state = view({ agents: { reviewer: "completed" } });
    state.members.find((member) => member.id === "reviewer")!.confidence = 0;
    expect(stopStatus("review", state)).toBe("0% confidence");
  });
});

describe("waitingNote", () => {
  it("promises a start only while the run is active", () => {
    expect(waitingNote("review", view())).toBe("Name reviewer starts when the work before it arrives.");
    for (const status of ["cancelled", "failed"] as const) {
      expect(waitingNote("review", view({ status }))).toBe("Name reviewer did not start. Retry the run to get this.");
    }
  });
});

describe("referenceTopic", () => {
  it("keeps the topic and hides internal ids", () => {
    expect(referenceTopic("Finding · Market research")).toBe("Market research");
    expect(referenceTopic("Decision · artifact-11")).toBeNull();
    expect(referenceTopic("Revision · revision-product")).toBeNull();
    expect(referenceTopic(undefined)).toBeNull();
  });
});
