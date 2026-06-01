import { apiRequest } from "./apiClient";
import type { ExportStatusResponse } from "../types/export";

export function getExportStatus(projectId: string, userId: string) {
  return apiRequest<ExportStatusResponse>(
    `/projects/${encodeURIComponent(projectId)}/exports/status?user_id=${encodeURIComponent(userId)}`,
  );
}
