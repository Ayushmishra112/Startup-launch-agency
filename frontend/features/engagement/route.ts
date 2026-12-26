import type { AgencyMember, AgentRole, AgentStatus, DiscussionEvent, ReportSection } from "../../types/engagement";
import type { EngagementStatus } from "./types";

export type StopId =
  | "brief" | "business" | "market" | "competition" | "product"
  | "technical" | "gtm" | "review" | "verdict";

export interface Stop {
  id: StopId;
  agentId: AgentRole;
  sectionId?: string;
  title: string;
  /** Shown before a run exists, when there are no agent names yet. */
  role: string;
  /** Position in the 1344 x 350 map drawing. */
  x: number;
  y: number;
  builtOn: StopId[];
  branch?: boolean;
}

export interface RouteView {
  engagement: { status: EngagementStatus; phase: string };
  members: AgencyMember[];
  events: DiscussionEvent[];
  sections: ReportSection[];
}

// Mirrors the order of work in the backend's agent runner.
export const STOPS: Stop[] = [
  { id: "brief", agentId: "ceo", title: "The brief", role: "Engagement CEO", x: 60, y: 160, builtOn: [] },
  { id: "business", agentId: "business-analyst", sectionId: "business", title: "Business thesis", role: "Business Analyst", x: 235, y: 160, builtOn: ["brief"] },
  { id: "market", agentId: "market-research", sectionId: "market", title: "Market", role: "Market Research", x: 440, y: 50, builtOn: ["business"], branch: true },
  { id: "competition", agentId: "competitor-analysis", sectionId: "competition", title: "Competition", role: "Competitive Intelligence", x: 440, y: 265, builtOn: ["business"], branch: true },
  { id: "product", agentId: "product-manager", sectionId: "product", title: "MVP definition", role: "Product Strategy", x: 665, y: 160, builtOn: ["market", "competition"] },
  { id: "technical", agentId: "technical-architect", sectionId: "technical", title: "Technical plan", role: "Technical Architecture", x: 885, y: 50, builtOn: ["product"], branch: true },
  { id: "gtm", agentId: "go-to-market", sectionId: "gtm", title: "Go-to-market", role: "Go-to-Market", x: 885, y: 265, builtOn: ["product"], branch: true },
  { id: "review", agentId: "reviewer", sectionId: "review", title: "Review", role: "Quality & Review", x: 1100, y: 160, builtOn: ["technical", "gtm"] },
  { id: "verdict", agentId: "ceo", title: "Verdict", role: "Engagement CEO", x: 1275, y: 160, builtOn: ["review"] },
];

export const EDGES: Array<{ from: StopId; to: StopId; d: string }> = [
  { from: "brief", to: "business", d: "M60 160H235" },
  { from: "business", to: "market", d: "M235 160H290L400 50H440" },
  { from: "business", to: "competition", d: "M235 160H290L395 265H440" },
  { from: "market", to: "product", d: "M440 50H500L610 160H665" },
  { from: "competition", to: "product", d: "M440 265H505L610 160H665" },
  { from: "product", to: "technical", d: "M665 160H720L830 50H885" },
  { from: "product", to: "gtm", d: "M665 160H720L825 265H885" },
  { from: "technical", to: "review", d: "M885 50H945L1055 160H1100" },
  { from: "gtm", to: "review", d: "M885 265H950L1055 160H1100" },
  { from: "review", to: "verdict", d: "M1100 160H1275" },
];

/** The way back from the review to each stop it can send work to. */
export const RETURN_PATHS: Partial<Record<StopId, string>> = {
  business: "M1100 160H235",
  market: "M1100 160H665H610L500 50H440",
  competition: "M1100 160H665H610L505 265H440",
  product: "M1100 160H665",
  technical: "M1100 160H1055L945 50H885",
  gtm: "M1100 160H1055L950 265H885",
};

export function stopById(id: StopId): Stop {
  return STOPS.find((stop) => stop.id === id) as Stop;
}

export function memberFor(id: StopId, view: RouteView): AgencyMember | undefined {
  return view.members.find((member) => member.id === stopById(id).agentId);
}

/** The stop's report section, once it has something to read. */
export function sectionFor(id: StopId, view: RouteView): ReportSection | undefined {
  const { sectionId } = stopById(id);
  return view.sections.find((section) => section.id === sectionId && section.status !== "queued");
}

export function stopState(id: StopId, view: RouteView): AgentStatus {
  const { status, phase } = view.engagement;
  if (id === "brief") {
    if (view.events.length) return "completed";
    return status === "active" ? "working" : "error";
  }
  if (id === "verdict") {
    if (status === "completed") return "completed";
    if (status === "active") return phase === "Executive synthesis" ? "working" : "waiting";
    // Stopped or failed with the review already in: the summary is what broke.
    return sectionFor("review", view) ? "error" : "waiting";
  }
  return memberFor(id, view)?.status ?? "waiting";
}

/** The label under a stop on the map. */
export function stopStatus(id: StopId, view: RouteView): string {
  switch (stopState(id, view)) {
    case "waiting":
      return "Waiting";
    case "working":
      return "Working";
    case "error":
      return view.engagement.status === "cancelled" ? "Stopped" : "Failed";
    case "completed": {
      // The brief is a handoff, so it carries no score of its own.
      const confidence = id === "brief" ? undefined : memberFor(id, view)?.confidence;
      return confidence === undefined ? "Done" : `${confidence}% confidence`;
    }
  }
}

/** What a stop with nothing to read and nothing under way says about itself. */
export function waitingNote(id: StopId, view: RouteView): string {
  const name = memberFor(id, view)?.name;
  return view.engagement.status === "active"
    ? `${name} starts when the work before it arrives.`
    : `${name} did not start. Retry the run to get this.`;
}

export function edgeState(from: StopId, to: StopId, view: RouteView): "idle" | "done" | "live" {
  const delivered = (id: StopId) => stopState(id, view) === "completed" || Boolean(sectionFor(id, view));
  if (!delivered(from)) return "idle";
  if (view.engagement.status === "active" && stopState(to, view) === "working") return "live";
  return delivered(to) ? "done" : "idle";
}

export function returnTargets(view: RouteView): StopId[] {
  // A section arrives just before its agent is marked done, so "working with a
  // section" only means rework once the reviewer has challenged something.
  const challenged = view.events.some((event) => event.kind === "challenge");
  return STOPS.filter(({ id, agentId }) => {
    if (!RETURN_PATHS[id]) return false;
    const revised = view.events.some((event) => event.kind === "revision" && event.senderId === agentId);
    const reworking = challenged && stopState(id, view) === "working" && Boolean(sectionFor(id, view));
    return revised || reworking;
  }).map((stop) => stop.id);
}

function workingSpecialist(view: RouteView): Stop | undefined {
  const working = STOPS.filter((stop) => stop.agentId !== "ceo" && stopState(stop.id, view) === "working");
  // During a revision the reviewer is still marked as working; the revision is the news.
  return working.find((stop) => stop.id !== "review") ?? working[0];
}

/** The stop to show when the reader has not picked one. */
export function followStop(view: RouteView): StopId {
  const errored = STOPS.filter((stop) => stopState(stop.id, view) === "error");
  const current = workingSpecialist(view) ?? errored.find((stop) => stop.agentId !== "ceo") ?? errored[0];
  if (current) return current.id;
  if (stopState("verdict", view) === "working") return "verdict";
  const latest = [...STOPS].reverse().find((stop) => sectionFor(stop.id, view));
  return latest?.id ?? "brief";
}

export function activityLine(view: RouteView): string {
  switch (view.engagement.status) {
    case "completed":
      return "The final recommendation is ready";
    case "cancelled":
      return "Stopped. You can retry.";
    case "failed":
      return "The run failed before the report was finished. You can retry.";
    case "active": {
      const stop = workingSpecialist(view);
      const member = stop && memberFor(stop.id, view);
      return stop && member ? `${member.name} is working on ${stop.title}` : "Preparing the next assignment";
    }
  }
}

/** "Finding · Market research" reads as "Market research"; artifact and revision ids are dropped. */
export function referenceTopic(reference?: string): string | null {
  const topic = reference?.split(" · ").pop();
  return topic && !/^(artifact|revision)-/.test(topic) ? topic : null;
}
