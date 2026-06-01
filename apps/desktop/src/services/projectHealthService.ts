import { apiRequest } from "./apiClient";
import type { ProjectHealthResponse, ProjectRepairResponse } from "../types/projectHealth";

export function getProjectHealth(projectId: string, userId: string) {
  return apiRequest<ProjectHealthResponse>(
    `/project-health/projects/${encodeURIComponent(projectId)}?user_id=${encodeURIComponent(userId)}`,
  );
}

export function repairProject(projectId: string, userId: string) {
  return apiRequest<ProjectRepairResponse>(
    `/project-health/projects/${encodeURIComponent(projectId)}/repair`,
    {
      method: "POST",
      body: {
        user_id: userId,
        repair_missing_folders: true,
        repair_missing_placeholder_files: true,
        do_not_overwrite_existing: true,
      },
    },
  );
}
