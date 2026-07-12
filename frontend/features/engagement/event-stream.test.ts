import { describe, expect, it } from "vitest";

import { parseAgencyEvent } from "./event-stream";

const envelope = {
  event_id: 1,
  engagement_id: "eng-test",
  timestamp: "2026-07-12T10:00:00Z",
};

describe("agency event parser", () => {
  it("accepts a valid typed status event", () => {
    const event = parseAgencyEvent(
      JSON.stringify({
        ...envelope,
        event_type: "agent.status_changed",
        payload: {
          agent_id: "ceo",
          status: "working",
          current_task: "Preparing brief",
          confidence: null,
        },
      }),
    );

    expect(event.event_type).toBe("agent.status_changed");
    expect(event.event_id).toBe(1);
  });

  it("rejects incomplete report payloads before they reach the UI", () => {
    expect(() =>
      parseAgencyEvent(
        JSON.stringify({
          ...envelope,
          event_type: "report.section_updated",
          payload: {
            section: {
              id: "business",
              number: "01",
              title: "Business thesis",
              owner: "Theo Brooks",
              status: "ready",
              summary: "Summary without required highlights.",
            },
            completed_sections: 1,
          },
        }),
      ),
    ).toThrow("Invalid agency event");
  });

  it("rejects contradictory terminal engagement status", () => {
    expect(() =>
      parseAgencyEvent(
        JSON.stringify({
          ...envelope,
          event_type: "engagement.completed",
          payload: {
            status: "active",
            phase: "Recommendation ready",
            client: "Project Test",
          },
        }),
      ),
    ).toThrow("Invalid agency event");
  });

  it("accepts a typed stream reset handshake", () => {
    const event = parseAgencyEvent(
      JSON.stringify({
        ...envelope,
        event_id: 9,
        event_type: "stream.reset",
        payload: {
          latest_event_id: 9,
          reason: "replay_unavailable",
        },
      }),
    );

    expect(event.event_type).toBe("stream.reset");
    if (event.event_type !== "stream.reset") throw new Error("Expected stream reset");
    expect(event.payload.latest_event_id).toBe(9);
  });

  it("rejects JSON whose payload does not match its event type", () => {
    expect(() =>
      parseAgencyEvent(
        JSON.stringify({
          ...envelope,
          event_type: "agent.message_created",
          payload: {
            agent_id: "ceo",
            status: "working",
            current_task: "Preparing brief",
          },
        }),
      ),
    ).toThrow("Invalid agency event");
  });
});
