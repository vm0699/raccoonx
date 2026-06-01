import { apiRequest } from "./apiClient";
import type { PromptSaveRequest, PromptSessionResponse } from "../types/promptSession";

export function savePrompt(projectId: string, request: PromptSaveRequest) {
  return apiRequest<PromptSessionResponse>(
    `/projects/${encodeURIComponent(projectId)}/prompt`,
    {
      method: "POST",
      body: request,
    },
  );
}

export function getPromptSession(projectId: string, userId: string) {
  return apiRequest<PromptSessionResponse>(
    `/projects/${encodeURIComponent(projectId)}/prompt-session?user_id=${encodeURIComponent(userId)}`,
  );
}
