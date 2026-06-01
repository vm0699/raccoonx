import { apiRequest } from "./apiClient";
import type {
  ClarificationAnswer,
  ClarificationAnswersResponse,
  ClarificationGenerateResponse,
} from "../types/clarification";
import type {
  DesignOptionSelectResponse,
  DesignOptionsReadResponse,
  DesignOptionsResponse,
} from "../types/designOption";
import type { AiStatusResponse } from "../types/ai";

export function getAiStatus() {
  return apiRequest<AiStatusResponse>("/ai/status");
}

export function generateClarifications(projectId: string, userId: string) {
  return apiRequest<ClarificationGenerateResponse>(
    `/ai/projects/${encodeURIComponent(projectId)}/generate-clarifications`,
    {
      method: "POST",
      body: { user_id: userId },
    },
  );
}

export function submitClarificationAnswers(
  projectId: string,
  userId: string,
  answers: ClarificationAnswer[],
) {
  return apiRequest<ClarificationAnswersResponse>(
    `/ai/projects/${encodeURIComponent(projectId)}/clarifications/answers`,
    {
      method: "PATCH",
      body: { user_id: userId, answers },
    },
  );
}

export function generateDesignOptions(
  projectId: string,
  userId: string,
  optionCount: number,
) {
  return apiRequest<DesignOptionsResponse>(
    `/ai/projects/${encodeURIComponent(projectId)}/generate-design-options`,
    {
      method: "POST",
      body: { user_id: userId, option_count: optionCount },
    },
  );
}

export function selectDesignOption(projectId: string, userId: string, optionId: string) {
  return apiRequest<DesignOptionSelectResponse>(
    `/ai/projects/${encodeURIComponent(projectId)}/select-design-option`,
    {
      method: "POST",
      body: { user_id: userId, option_id: optionId },
    },
  );
}

export function getDesignOptions(projectId: string, userId: string) {
  return apiRequest<DesignOptionsReadResponse>(
    `/projects/${encodeURIComponent(projectId)}/design-options?user_id=${encodeURIComponent(userId)}`,
  );
}
