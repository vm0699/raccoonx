import { apiRequest } from "./apiClient";
import type {
  LearningBuildResponse,
  LearningExportBundleResponse,
  LearningStatusResponse,
  TrainingManifestResponse,
} from "../types/learning";

export function getLearningStatus(projectId: string, userId: string) {
  return apiRequest<LearningStatusResponse>(
    `/learning/projects/${encodeURIComponent(projectId)}/status?user_id=${encodeURIComponent(userId)}`,
  );
}

export function buildLearningMemory(projectId: string, userId: string) {
  return apiRequest<LearningBuildResponse>(
    `/learning/projects/${encodeURIComponent(projectId)}/build`,
    {
      method: "POST",
      body: {
        user_id: userId,
        include_obsidian: true,
        include_global_datasets: true,
        include_retrieval_index: true,
      },
    },
  );
}

export function getTrainingManifest() {
  return apiRequest<TrainingManifestResponse>("/learning/training/manifest");
}

export function exportLearningBundle(userId: string) {
  return apiRequest<LearningExportBundleResponse>("/learning/export-bundle", {
    method: "POST",
    body: {
      user_id: userId,
      format: "local_folder",
      include_obsidian: true,
      include_jsonl: true,
      include_project_memory: true,
    },
  });
}
