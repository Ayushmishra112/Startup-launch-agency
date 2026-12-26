import { describe, expect, it } from "vitest";

import { hydrateSnapshot, reduceAgencyEvent } from "./event-reducer";
import type { AgencyEvent, EngagementSnapshotDto } from "./types";

const snapshot: EngagementSnapshotDto = {
  id: "eng-test",
  client: "New engagement",
  idea: "An AI tutor for engineering students that uses guided practice.",
  status: "active",
  phase: "Project intake",
  created_at: "2026-07-12T10:00:00Z",
  updated_at: "2026-07-12T10:00:00Z",
  completed_sections: 0,
  total_sections: 7,
  last_event_id: 0,
  agents: {
    ceo: {
      id: "ceo",
      initials: "MC",
      name: "Mara Chen",
      title: "Engagement CEO",
      status: "working",
      current_task: "Preparing the project brief",
      confidence: null,
    },
  },
  messages: [],
  report_sections: [
    {
      id: "business",
      number: "01",
      title: "Business thesis",
      owner: "Theo Brooks",
      status: "queued",
      summary: "Waiting for the assigned specialist.",
      highlights: [],
      confidence: null,
      updated_at: null,
    },
  ],
};

describe("engagement event reducer", () => {
  it("hydrates API snake_case fields into dashboard view state", () => {
    const state = hydrateSnapshot(snapshot);

    expect(state.engagement.id).toBe("eng-test");
    expect(state.members[0].currentTask).toBe("Preparing the project brief");
    expect(state.sections[0].status).toBe("queued");
    expect(state.lastEventId).toBe(0);
  });

  it("does not claim to be connecting to a run that has already ended", () => {
    expect(hydrateSnapshot(snapshot).connection).toBe("connecting");
    for (const status of ["completed", "failed", "cancelled"] as const) {
      expect(hydrateSnapshot({ ...snapshot, status }).connection).toBe("offline");
    }
  });

  it("applies agent events once and ignores replayed event ids", () => {
    const initial = hydrateSnapshot(snapshot);
    const event: AgencyEvent = {
      event_id: 1,
      engagement_id: "eng-test",
      event_type: "agent.status_changed",
      timestamp: "2026-07-12T10:01:00Z",
      payload: {
        agent_id: "ceo",
        status: "completed",
        current_task: "Brief delivered",
        confidence: 91,
      },
    };

    const updated = reduceAgencyEvent(initial, event);
    const replayed = reduceAgencyEvent(updated, event);

    expect(updated.members[0]).toMatchObject({
      status: "completed",
      currentTask: "Brief delivered",
      confidence: 91,
    });
    expect(updated.lastEventId).toBe(1);
    expect(replayed).toBe(updated);
  });

  it("rejects sequence gaps instead of silently advancing the cursor", () => {
    const initial = hydrateSnapshot(snapshot);
    const event: AgencyEvent = {
      event_id: 2,
      engagement_id: "eng-test",
      event_type: "engagement.updated",
      timestamp: "2026-07-12T10:01:00Z",
      payload: {
        status: "active",
        phase: "Market validation",
        client: "Project Test",
      },
    };

    expect(() => reduceAgencyEvent(initial, event)).toThrow("Agency event sequence gap");
  });

  it("surfaces a terminal cancellation", () => {
    const initial = hydrateSnapshot(snapshot);
    const event: AgencyEvent = {
      event_id: 1,
      engagement_id: "eng-test",
      event_type: "engagement.cancelled",
      timestamp: "2026-07-12T10:00:01Z",
      payload: {
        status: "cancelled",
        phase: "Engagement cancelled",
        client: "Project Test",
      },
    };

    const cancelled = reduceAgencyEvent(initial, event);

    expect(cancelled.engagement.status).toBe("cancelled");
    expect(cancelled.engagement.phase).toBe("Engagement cancelled");
  });

  it("surfaces a typed terminal failure", () => {
    const initial = hydrateSnapshot(snapshot);
    const event: AgencyEvent = {
      event_id: 1,
      engagement_id: "eng-test",
      event_type: "engagement.failed",
      timestamp: "2026-07-12T10:01:00Z",
      payload: {
        status: "failed",
        phase: "Engagement failed",
        client: "Project Test",
        error: "Agency execution failed",
      },
    };

    const failed = reduceAgencyEvent(initial, event);

    expect(failed.engagement.status).toBe("failed");
    expect(failed.error).toBe("Agency execution failed");
  });

  it.each([
    ["engagement.failed", "failed", "Execution interrupted"],
    ["engagement.cancelled", "cancelled", "Cancelled by user"],
  ] as const)("marks working agents as broken on %s, as the backend does", (eventType, status, task) => {
    const initial = hydrateSnapshot({
      ...snapshot,
      agents: {
        ...snapshot.agents,
        reviewer: { ...snapshot.agents.ceo, id: "reviewer", status: "waiting", current_task: "Waiting for assignment" },
      },
    });

    const ended = reduceAgencyEvent(initial, {
      event_id: 1,
      engagement_id: "eng-test",
      event_type: eventType,
      timestamp: "2026-07-12T10:01:00Z",
      payload: { status, phase: "Ended", client: "New engagement", error: "Agency execution failed" },
    } as AgencyEvent);

    expect(ended.members[0]).toMatchObject({ status: "error", currentTask: task });
    expect(ended.members[1]).toMatchObject({ status: "waiting", currentTask: "Waiting for assignment" });
  });

  it("adds discussion messages and replaces report sections", () => {
    const initial = hydrateSnapshot(snapshot);
    const messageEvent: AgencyEvent = {
      event_id: 1,
      engagement_id: "eng-test",
      event_type: "agent.message_created",
      timestamp: "2026-07-12T10:01:00Z",
      payload: {
        message: {
          id: "msg-01",
          sender_id: "ceo",
          sender_name: "Mara Chen",
          sender_title: "Engagement CEO",
          initials: "MC",
          kind: "assignment",
          timestamp: "2026-07-12T10:01:00Z",
          message: "Business Analyst, frame the problem.",
          reference: "Assignment · Business thesis",
        },
      },
    };
    const reportEvent: AgencyEvent = {
      event_id: 2,
      engagement_id: "eng-test",
      event_type: "report.section_updated",
      timestamp: "2026-07-12T10:02:00Z",
      payload: {
        section: {
          ...snapshot.report_sections[0],
          status: "ready",
          summary: "A focused business thesis.",
          confidence: 88,
          updated_at: "2026-07-12T10:02:00Z",
        },
        completed_sections: 1,
      },
    };

    const withMessage = reduceAgencyEvent(initial, messageEvent);
    const withReport = reduceAgencyEvent(withMessage, reportEvent);

    expect(withMessage.events).toHaveLength(1);
    expect(withMessage.events[0].senderName).toBe("Mara Chen");
    expect(withMessage.events[0].timestamp).toBe("10:01:00");
    expect(withReport.sections[0]).toMatchObject({
      status: "ready",
      confidence: 88,
      updatedAt: "Updated 10:02:00",
    });
    expect(withReport.engagement.completedSections).toBe(1);
  });
});
