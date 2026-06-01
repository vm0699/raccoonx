import { apiRequest } from "./apiClient";
import type { CadEditApplyResponse, CadEditInterpretResponse, CadPlanPatch } from "../types/cadEdit";
import type { EditableParametersResponse, ParameterUpdateResponse } from "../types/parameter";

export function getEditableParameters(projectId: string, userId: string) {
  return apiRequest<EditableParametersResponse>(
    `/cad-editing/projects/${encodeURIComponent(projectId)}/parameters?user_id=${encodeURIComponent(userId)}`,
  );
}

export function updateParametersAndRegenerate(
  projectId: string,
  userId: string,
  updates: Record<string, string | number | boolean>,
) {
  return apiRequest<ParameterUpdateResponse>(
    `/cad-editing/projects/${encodeURIComponent(projectId)}/parameters`,
    {
      method: "PATCH",
      body: {
        user_id: userId,
        updates,
        regenerate: true,
      },
    },
  );
}

export function interpretCadEdit(projectId: string, userId: string, editRequest: string) {
  return apiRequest<CadEditInterpretResponse>(
    `/cad-editing/projects/${encodeURIComponent(projectId)}/interpret-edit`,
    {
      method: "POST",
      body: {
        user_id: userId,
        edit_request: editRequest,
      },
    },
  );
}

export function applyCadEdit(
  projectId: string,
  userId: string,
  editRequest: string,
  patch: CadPlanPatch,
) {
  return apiRequest<CadEditApplyResponse>(
    `/cad-editing/projects/${encodeURIComponent(projectId)}/apply-edit`,
    {
      method: "POST",
      body: {
        user_id: userId,
        edit_request: editRequest,
        patch,
        regenerate: true,
      },
    },
  );
}
