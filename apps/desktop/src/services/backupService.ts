import { apiRequest } from "./apiClient";
import type { ProjectBackupResponse, ProjectExportBundleResponse } from "../types/backup";

export function createProjectBackup(projectId: string, userId: string) {
  return apiRequest<ProjectBackupResponse>(
    `/backups/projects/${encodeURIComponent(projectId)}/create`,
    {
      method: "POST",
      body: {
        user_id: userId,
        include_cad_files: true,
        include_learning_memory: true,
        include_logs: true,
      },
    },
  );
}

export function createProjectExportBundle(projectId: string, userId: string) {
  return apiRequest<ProjectExportBundleResponse>(
    `/backups/projects/${encodeURIComponent(projectId)}/export-bundle`,
    {
      method: "POST",
      body: {
        user_id: userId,
        include_cad_files: true,
        include_obsidian_notes: true,
        include_training_example: true,
      },
    },
  );
}
