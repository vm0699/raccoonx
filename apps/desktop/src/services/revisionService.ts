import { apiRequest } from "./apiClient";
import type {
  RevisionDetailResponse,
  RevisionListResponse,
  RevisionRestoreResponse,
} from "../types/revision";

export function listRevisions(projectId: string, userId: string) {
  return apiRequest<RevisionListResponse>(
    `/revisions/projects/${encodeURIComponent(projectId)}?user_id=${encodeURIComponent(userId)}`,
  );
}

export function getRevision(projectId: string, revisionId: string, userId: string) {
  return apiRequest<RevisionDetailResponse>(
    `/revisions/projects/${encodeURIComponent(projectId)}/${encodeURIComponent(revisionId)}?user_id=${encodeURIComponent(userId)}`,
  );
}

export function restoreRevision(projectId: string, revisionId: string, userId: string) {
  return apiRequest<RevisionRestoreResponse>(
    `/revisions/projects/${encodeURIComponent(projectId)}/${encodeURIComponent(revisionId)}/restore`,
    {
      method: "POST",
      body: {
        user_id: userId,
      },
    },
  );
}
