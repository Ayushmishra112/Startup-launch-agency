export type AgentStatus = "waiting" | "working" | "completed" | "error";
export type AgentRole =
  | "ceo"
  | "business-analyst"
  | "market-research"
  | "competitor-analysis"
  | "product-manager"
  | "technical-architect"
  | "go-to-market"
  | "reviewer";

export interface AgencyMember {
  id: AgentRole;
  initials: string;
  name: string;
  title: string;
  status: AgentStatus;
  currentTask: string;
  confidence?: number;
}

export type DiscussionKind = "assignment" | "finding" | "challenge" | "decision" | "revision";

export interface DiscussionEvent {
  id: string;
  senderId: AgentRole;
  senderName: string;
  senderTitle: string;
  initials: string;
  kind: DiscussionKind;
  timestamp: string;
  message: string;
  reference?: string;
}

export type ReportSectionStatus = "queued" | "drafting" | "ready" | "review";

export interface ReportSection {
  id: string;
  number: string;
  title: string;
  owner: string;
  status: ReportSectionStatus;
  summary: string;
  highlights: string[];
  confidence?: number;
  updatedAt?: string;
}

export interface DemoEngagement {
  id: string;
  client: string;
  idea: string;
  status: "active" | "completed" | "failed" | "cancelled";
  phase: string;
  elapsed: string;
  completedSections: number;
  totalSections: number;
}
