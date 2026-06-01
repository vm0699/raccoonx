import { apiRequest } from "./apiClient";
import type { FreeCadPathUpdateRequest, FreeCadStatusResponse } from "../types/freecad";

export function getFreeCadStatus(userId: string) {
  return apiRequest<FreeCadStatusResponse>(
    `/freecad/status?user_id=${encodeURIComponent(userId)}`,
  );
}

export function updateFreeCadPath(userId: string, request: FreeCadPathUpdateRequest) {
  return apiRequest<FreeCadStatusResponse>(`/freecad/settings/${encodeURIComponent(userId)}`, {
    method: "PATCH",
    body: request,
  });
}
