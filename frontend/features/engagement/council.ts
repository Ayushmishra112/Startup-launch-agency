import type { AgencyMember, AgentRole, DiscussionEvent, ReportSection } from "../../types/engagement";
import type { EngagementStatus } from "./types";

export type SeatId = "you" | "kai" | "amara" | "theo" | "mara" | "sofia" | "jonas" | "elena" | "rowan";
export type Face = "calm" | "talk" | "think" | "worry" | "glad";

export interface Seat {
  id: SeatId;
  agentId: AgentRole | null;
  /** Fallback for the start screen; a run supplies the real name. */
  name: string;
  role: string;
  /** Centre of the seat in the 1440 x 700 scene. */
  x: number;
  sectionId?: string;
}

export interface CouncilView {
  engagement: { status: EngagementStatus };
  members: AgencyMember[];
  events: DiscussionEvent[];
  sections: ReportSection[];
}

export const SEATS: Seat[] = [
  { id: "you", agentId: null, name: "You", role: "Founder", x: 125 },
  { id: "kai", agentId: "competitor-analysis", name: "Kai Laurent", role: "Competition", x: 270, sectionId: "competition" },
  { id: "amara", agentId: "market-research", name: "Amara Nwosu", role: "Market research", x: 420, sectionId: "market" },
  { id: "theo", agentId: "business-analyst", name: "Theo Brooks", role: "Business analyst", x: 565, sectionId: "business" },
  { id: "mara", agentId: "ceo", name: "Mara Chen", role: "CEO, chairs the table", x: 720 },
  { id: "sofia", agentId: "product-manager", name: "Sofia Patel", role: "Product", x: 875, sectionId: "product" },
  { id: "jonas", agentId: "technical-architect", name: "Jonas Okafor", role: "Architecture", x: 1020, sectionId: "technical" },
  { id: "elena", agentId: "go-to-market", name: "Elena Rossi", role: "Go-to-market", x: 1170, sectionId: "gtm" },
  { id: "rowan", agentId: "reviewer", name: "Rowan Hale", role: "Reviewer", x: 1315, sectionId: "review" },
];

export function seatFor(agentId: AgentRole): Seat {
  return SEATS.find((seat) => seat.agentId === agentId) as Seat;
}

export function facesLeft(seat: Seat, speaker: Seat): boolean {
  // The speaker looks in toward the middle; everyone else looks at the speaker.
  return seat.id === speaker.id ? seat.x > 720 : seat.x > speaker.x;
}

export function readingDelay(message: string): number {
  return Math.min(9000, Math.max(3200, message.length * 38));
}

export function clampTurn(turn: number, events: DiscussionEvent[]): number {
  return Math.max(0, Math.min(turn, events.length - 1));
}

export function initialTurn(view: CouncilView): number {
  return view.engagement.status === "active" ? 0 : clampTurn(view.events.length - 1, view.events);
}

const atLatest = (view: CouncilView, turn: number) => turn >= view.events.length - 1;

export function isDecided(view: CouncilView, turn: number): boolean {
  return view.engagement.status === "completed" && atLatest(view, turn);
}

export function papersAt(view: CouncilView, turn: number): SeatId[] {
  const said = view.events.slice(0, turn + 1);
  return SEATS.filter((seat) => {
    const delivered = view.sections.some((section) => section.id === seat.sectionId && section.status !== "queued");
    if (!delivered) return false;
    // Replaying: the paper appears once its author has said something other than a challenge.
    return atLatest(view, turn) || said.some((event) => event.senderId === seat.agentId && event.kind !== "challenge");
  }).map((seat) => seat.id);
}

/** Who the challenge at this turn is aimed at. The message does not say, so look at who redoes their work. */
export function challengedAt(view: CouncilView, turn: number): AgentRole[] {
  if (view.events[turn]?.kind !== "challenge") return [];
  const revised = view.events.slice(turn + 1).filter((event) => event.kind === "revision").map((event) => event.senderId);
  if (revised.length) return revised;
  return view.members
    .filter((member) => member.id !== "reviewer" && member.id !== "ceo" && member.status === "working")
    .map((member) => member.id);
}

export function thinkingAt(view: CouncilView, turn: number): AgentRole[] {
  const speaker = view.events[turn]?.senderId;
  if (!atLatest(view, turn)) {
    const next = view.events[turn + 1].senderId;
    return next === speaker ? [] : [next];
  }
  if (view.engagement.status !== "active") return [];
  return view.members
    .filter((member) => member.status === "working" && member.id !== "ceo" && member.id !== speaker)
    .map((member) => member.id);
}

/** "Finding · Market research" reads as "Market research"; artifact and revision ids are dropped. */
export function referenceTopic(reference?: string): string | null {
  const topic = reference?.split(" · ").pop();
  return topic && !/^(artifact|revision)-/.test(topic) ? topic : null;
}

/** Places the 1440 x 700 scene in the window. Narrow screens see part of the table, centred on the speaker. */
export function fitStage(width: number, height: number, focusX: number) {
  if (width >= 900) {
    // Leave room for the 52px bar and the 86px dock.
    const scale = Math.min(width / 1440, Math.max(0.55, (height - 138) / 700));
    return { scale, x: (width - 1440 * scale) / 2, y: 0, height: 700 * scale };
  }
  const scale = Math.max(0.58, width / 720);
  const x = Math.min(0, Math.max(width - 1440 * scale, width / 2 - focusX * scale));
  return { scale, x, y: -200 * scale, height: 500 * scale };
}
