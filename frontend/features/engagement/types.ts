import type {
  AgencyMember,
  AgentStatus,
  DemoEngagement,
  DiscussionEvent,
  DiscussionKind,
  ReportSection,
  ReportSectionStatus,
} from "@/types/engagement";

export type EngagementStatus = "active" | "completed" | "failed" | "cancelled";

export interface AgentStateDto {
  id: string;
  initials: string;
  name: string;
  title: string;
  status: AgentStatus;
  current_task: string;
  confidence: number | null;
}

export interface DiscussionMessageDto {
  id: string;
  sender_id: string;
  sender_name: string;
  sender_title: string;
  initials: string;
  kind: DiscussionKind;
  timestamp: string;
  message: string;
  reference: string | null;
}

export interface ReportSectionDto {
  id: string;
  number: string;
  title: string;
  owner: string;
  status: ReportSectionStatus;
  summary: string;
  highlights: string[];
  confidence: number | null;
  updated_at: string | null;
}

export interface EngagementSnapshotDto {
  id: string;
  client: string;
  idea: string;
  status: EngagementStatus;
  phase: string;
  created_at: string;
  updated_at: string;
  completed_sections: number;
  total_sections: number;
  last_event_id: number;
  agents: Record<string, AgentStateDto>;
  messages: DiscussionMessageDto[];
  report_sections: ReportSectionDto[];
}

interface EventEnvelope {
  event_id: number;
  engagement_id: string;
  timestamp: string;
}

export type AgencyEvent =
  | (EventEnvelope & {
      event_type: "agent.status_changed";
      payload: {
        agent_id: string;
        status: AgentStatus;
        current_task: string;
        confidence: number | null;
      };
    })
  | (EventEnvelope & {
      event_type: "agent.message_created";
      payload: { message: DiscussionMessageDto };
    })
  | (EventEnvelope & {
      event_type: "report.section_updated";
      payload: { section: ReportSectionDto; completed_sections: number };
    })
  | (EventEnvelope & {
      event_type: "engagement.updated" | "engagement.completed";
      payload: { status: EngagementStatus; phase: string; client: string };
    })
  | (EventEnvelope & {
      event_type: "engagement.failed";
      payload: { status: "failed"; phase: string; client: string; error: string };
    })
  | (EventEnvelope & {
      event_type: "engagement.cancelled";
      payload: { status: "cancelled"; phase: string; client: string };
    })
  | (EventEnvelope & {
      event_type: "stream.reset";
      payload: { latest_event_id: number; reason: "replay_unavailable" };
    });

export type StreamConnection = "connecting" | "live" | "reconnecting" | "offline";

export interface LiveEngagementState {
  engagement: DemoEngagement;
  members: AgencyMember[];
  events: DiscussionEvent[];
  sections: ReportSection[];
  lastEventId: number;
  connection: StreamConnection;
  error: string | null;
}
