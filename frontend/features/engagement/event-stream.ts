import { API_BASE_URL } from "./api";
import type { AgencyEvent, StreamConnection } from "./types";

const EVENT_TYPES: AgencyEvent["event_type"][] = [
  "engagement.updated",
  "agent.status_changed",
  "agent.message_created",
  "report.section_updated",
  "engagement.completed",
  "engagement.failed",
  "engagement.cancelled",
  "stream.reset",
];

const AGENT_STATUSES = new Set(["waiting", "working", "completed", "error"]);

const DISCUSSION_KINDS = new Set(["assignment", "finding", "challenge", "decision", "revision"]);
const REPORT_STATUSES = new Set(["queued", "drafting", "ready", "review"]);

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null;
}

function hasStrings(value: Record<string, unknown>, keys: string[]): boolean {
  return keys.every((key) => typeof value[key] === "string");
}

export function parseAgencyEvent(raw: string): AgencyEvent {
  let value: unknown;
  try {
    value = JSON.parse(raw);
  } catch {
    throw new Error("Invalid agency event");
  }

  if (
    !isRecord(value) ||
    !Number.isInteger(value.event_id) ||
    typeof value.engagement_id !== "string" ||
    typeof value.timestamp !== "string" ||
    typeof value.event_type !== "string" ||
    !EVENT_TYPES.includes(value.event_type as AgencyEvent["event_type"]) ||
    !isRecord(value.payload)
  ) {
    throw new Error("Invalid agency event");
  }

  const payload = value.payload;
  switch (value.event_type) {
    case "agent.status_changed":
      if (
        !hasStrings(payload, ["agent_id", "current_task"]) ||
        typeof payload.status !== "string" ||
        !AGENT_STATUSES.has(payload.status) ||
        !(payload.confidence === null || typeof payload.confidence === "number")
      ) {
        throw new Error("Invalid agency event");
      }
      break;
    case "agent.message_created":
      if (
        !isRecord(payload.message) ||
        !hasStrings(payload.message, ["id", "sender_id", "sender_name", "sender_title", "initials", "kind", "timestamp", "message"]) ||
        !DISCUSSION_KINDS.has(payload.message.kind as string) ||
        !(payload.message.reference === null || typeof payload.message.reference === "string")
      ) {
        throw new Error("Invalid agency event");
      }
      break;
    case "report.section_updated":
      if (
        !isRecord(payload.section) ||
        !hasStrings(payload.section, ["id", "number", "title", "owner", "status", "summary"]) ||
        !REPORT_STATUSES.has(payload.section.status as string) ||
        !Array.isArray(payload.section.highlights) ||
        !payload.section.highlights.every((item) => typeof item === "string") ||
        !(payload.section.confidence === null || typeof payload.section.confidence === "number") ||
        !(payload.section.updated_at === null || typeof payload.section.updated_at === "string") ||
        !Number.isInteger(payload.completed_sections)
      ) {
        throw new Error("Invalid agency event");
      }
      break;
    case "engagement.updated":
      if (!hasStrings(payload, ["status", "phase", "client"]) || payload.status !== "active") {
        throw new Error("Invalid agency event");
      }
      break;
    case "engagement.completed":
      if (!hasStrings(payload, ["status", "phase", "client"]) || payload.status !== "completed") {
        throw new Error("Invalid agency event");
      }
      break;
    case "engagement.failed":
      if (!hasStrings(payload, ["status", "phase", "client", "error"]) || payload.status !== "failed") {
        throw new Error("Invalid agency event");
      }
      break;
    case "engagement.cancelled":
      if (!hasStrings(payload, ["status", "phase", "client"]) || payload.status !== "cancelled") {
        throw new Error("Invalid agency event");
      }
      break;
    case "stream.reset":
      if (
        !Number.isInteger(payload.latest_event_id) ||
        payload.reason !== "replay_unavailable"
      ) {
        throw new Error("Invalid agency event");
      }
      break;
  }

  return value as unknown as AgencyEvent;
}

interface StreamCallbacks {
  onEvent: (event: AgencyEvent) => void;
  onConnection: (connection: StreamConnection) => void;
  onError: (message: string) => void;
  onGap: () => void;
}

export function connectToEngagementEvents(
  engagementId: string,
  afterEventId: number,
  callbacks: StreamCallbacks,
): () => void {
  const url = new URL(`${API_BASE_URL}/engagements/${engagementId}/events`);
  url.searchParams.set("after", String(afterEventId));
  const source = new EventSource(url);
  let cursor = afterEventId;

  source.onopen = () => {
    callbacks.onConnection("live");
    callbacks.onError("");
  };
  source.onerror = () => {
    callbacks.onConnection("reconnecting");
    callbacks.onError("Live updates interrupted. Reconnecting…");
  };

  const handleEvent = (rawEvent: Event) => {
    const message = rawEvent as MessageEvent<string>;
    try {
      const event = parseAgencyEvent(message.data);
      if (event.event_type === "stream.reset") {
        source.close();
        callbacks.onConnection("reconnecting");
        callbacks.onError("Replay history changed. Refreshing the canonical engagement…");
        callbacks.onGap();
        return;
      }
      if (event.event_id <= cursor) return;
      if (event.event_id !== cursor + 1) {
        source.close();
        callbacks.onConnection("reconnecting");
        callbacks.onError("Live update sequence changed. Refreshing the engagement…");
        callbacks.onGap();
        return;
      }
      cursor = event.event_id;
      callbacks.onEvent(event);
      if (
        event.event_type === "engagement.completed" ||
        event.event_type === "engagement.failed" ||
        event.event_type === "engagement.cancelled"
      ) {
        source.close();
        callbacks.onConnection("offline");
      }
    } catch {
      callbacks.onError("Received an invalid agency event.");
    }
  };

  EVENT_TYPES.forEach((eventType) => source.addEventListener(eventType, handleEvent));

  return () => {
    EVENT_TYPES.forEach((eventType) => source.removeEventListener(eventType, handleEvent));
    source.close();
    callbacks.onConnection("offline");
  };
}
