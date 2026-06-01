import { apiRequest } from "./apiClient";
import type { ProjectLogResponse, ProjectLogSummaryResponse } from "../types/logs";

export function getProjectLog(projectId: string, userId: string, kind: "generation" | "errors") {
  return apiRequest<ProjectLogResponse>(
    `/logs/projects/${encodeURIComponent(projectId)}?user_id=${encodeURIComponent(userId)}&kind=${kind}&tail=200`,
  );
}

export function getProjectLogSummary(projectId: string, userId: string) {
  return apiRequest<ProjectLogSummaryResponse>(
    `/logs/projects/${encodeURIComponent(projectId)}/summary?user_id=${encodeURIComponent(userId)}`,
  );
}
