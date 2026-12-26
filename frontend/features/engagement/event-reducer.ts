import type { AgencyMember, DiscussionEvent, ReportSection } from "@/types/engagement";
import type {
  AgencyEvent,
  AgentStateDto,
  DiscussionMessageDto,
  EngagementSnapshotDto,
  LiveEngagementState,
  ReportSectionDto,
} from "./types";

function formatEventTime(timestamp: string): string {
  return new Intl.DateTimeFormat("en", {
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
    hour12: false,
    timeZone: "UTC",
  }).format(new Date(timestamp));
}

function mapAgent(agent: AgentStateDto): AgencyMember {
  return {
    id: agent.id as AgencyMember["id"],
    initials: agent.initials,
    name: agent.name,
    title: agent.title,
    status: agent.status,
    currentTask: agent.current_task,
    confidence: agent.confidence ?? undefined,
  };
}

function mapMessage(message: DiscussionMessageDto): DiscussionEvent {
  return {
    id: message.id,
    senderId: message.sender_id as DiscussionEvent["senderId"],
    senderName: message.sender_name,
    senderTitle: message.sender_title,
    initials: message.initials,
    kind: message.kind,
    timestamp: formatEventTime(message.timestamp),
    message: message.message,
    reference: message.reference ?? undefined,
  };
}

function mapSection(section: ReportSectionDto): ReportSection {
  return {
    id: section.id,
    number: section.number,
    title: section.title,
    owner: section.owner,
    status: section.status,
    summary: section.summary,
    highlights: section.highlights,
    confidence: section.confidence ?? undefined,
    updatedAt: section.updated_at ? `Updated ${formatEventTime(section.updated_at)}` : undefined,
  };
}

export function hydrateSnapshot(snapshot: EngagementSnapshotDto): LiveEngagementState {
  return {
    engagement: {
      id: snapshot.id,
      client: snapshot.client,
      idea: snapshot.idea,
      status: snapshot.status,
      phase: snapshot.phase,
      elapsed: "0m 00s",
      completedSections: snapshot.completed_sections,
      totalSections: snapshot.total_sections,
    },
    members: Object.values(snapshot.agents).map(mapAgent),
    events: snapshot.messages.map(mapMessage),
    sections: snapshot.report_sections.map(mapSection),
    lastEventId: snapshot.last_event_id,
    connection: snapshot.status === "active" ? "connecting" : "offline",
    error: null,
  };
}

// The stream sends no agent updates when a run ends badly, so apply what the
// backend saves: whoever was working is now in error.
function interrupt(members: AgencyMember[], currentTask: string): AgencyMember[] {
  return members.map((member) =>
    member.status === "working" ? { ...member, status: "error", currentTask } : member,
  );
}

export function reduceAgencyEvent(
  state: LiveEngagementState,
  event: AgencyEvent,
): LiveEngagementState {
  if (event.event_id <= state.lastEventId) return state;
  if (event.event_id !== state.lastEventId + 1) {
    throw new Error("Agency event sequence gap");
  }

  const base = { ...state, lastEventId: event.event_id, connection: "live" as const };

  switch (event.event_type) {
    case "agent.status_changed":
      return {
        ...base,
        members: state.members.map((member) =>
          member.id === event.payload.agent_id
            ? {
                ...member,
                status: event.payload.status,
                currentTask: event.payload.current_task,
                confidence: event.payload.confidence ?? undefined,
              }
            : member,
        ),
      };
    case "agent.message_created":
      return { ...base, events: [...state.events, mapMessage(event.payload.message)] };
    case "report.section_updated":
      return {
        ...base,
        engagement: { ...state.engagement, completedSections: event.payload.completed_sections },
        sections: state.sections.map((section) =>
          section.id === event.payload.section.id ? mapSection(event.payload.section) : section,
        ),
      };
    case "engagement.updated":
    case "engagement.completed":
    case "engagement.cancelled":
      return {
        ...base,
        members:
          event.event_type === "engagement.cancelled"
            ? interrupt(state.members, "Cancelled by user")
            : state.members,
        engagement: {
          ...state.engagement,
          client: event.payload.client,
          phase: event.payload.phase,
          status: event.payload.status,
        },
      };
    case "stream.reset":
      return state;
    case "engagement.failed":
      return {
        ...base,
        error: event.payload.error,
        members: interrupt(state.members, "Execution interrupted"),
        engagement: {
          ...state.engagement,
          client: event.payload.client,
          phase: event.payload.phase,
          status: event.payload.status,
        },
      };
  }
}
