import type { EngagementSnapshotDto } from "./types";

export const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000/api/v1";

async function parseResponse<T>(response: Response): Promise<T> {
  if (!response.ok) {
    const detail = await response.text();
    throw new Error(detail || `Request failed with status ${response.status}`);
  }
  return response.json() as Promise<T>;
}

export async function createEngagement(startupIdea: string): Promise<EngagementSnapshotDto> {
  const response = await fetch(`${API_BASE_URL}/engagements`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ startup_idea: startupIdea }),
  });
  return parseResponse<EngagementSnapshotDto>(response);
}

export async function getEngagement(engagementId: string): Promise<EngagementSnapshotDto> {
  const response = await fetch(`${API_BASE_URL}/engagements/${engagementId}`, {
    cache: "no-store",
  });
  return parseResponse<EngagementSnapshotDto>(response);
}

async function runEngagementAction(
  engagementId: string,
  action: "cancel" | "retry",
): Promise<EngagementSnapshotDto> {
  const response = await fetch(`${API_BASE_URL}/engagements/${engagementId}/actions/${action}`, {
    method: "POST",
  });
  return parseResponse<EngagementSnapshotDto>(response);
}

export function cancelEngagement(engagementId: string): Promise<EngagementSnapshotDto> {
  return runEngagementAction(engagementId, "cancel");
}

export function retryEngagement(engagementId: string): Promise<EngagementSnapshotDto> {
  return runEngagementAction(engagementId, "retry");
}

export function engagementReportUrl(engagementId: string): string {
  return `${API_BASE_URL}/engagements/${engagementId}/report.md`;
}
