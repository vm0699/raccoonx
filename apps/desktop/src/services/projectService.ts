import { apiRequest } from "./apiClient";
import type {
  ProjectCreateRequest,
  ProjectListResponse,
  ProjectMetadata,
  ProjectResponse,
} from "../types/project";

export function listProjects(userId: string) {
  return apiRequest<ProjectListResponse>(
    `/projects?user_id=${encodeURIComponent(userId)}`,
  );
}

export function createProject(request: ProjectCreateRequest) {
  return apiRequest<ProjectResponse>("/projects", {
    method: "POST",
    body: request,
  });
}

export function getProject(userId: string, projectId: string) {
  return apiRequest<ProjectMetadata>(
    `/projects/${encodeURIComponent(projectId)}?user_id=${encodeURIComponent(userId)}`,
  );
}
