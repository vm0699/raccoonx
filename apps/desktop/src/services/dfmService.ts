import { apiRequest } from "./apiClient";
import type { DfmCheckResponse } from "../types/dfm";

export function requestDfmCheck(request: unknown) {
  return apiRequest<DfmCheckResponse>("/dfm/3d-printing-check", {
    method: "POST",
    body: request,
  });
}
