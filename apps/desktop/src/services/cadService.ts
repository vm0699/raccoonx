import { apiRequest } from "./apiClient";
import type { AllowedOperationsResponse, CadPlanValidationResponse } from "../types/cad";

export function getAllowedOperations() {
  return apiRequest<AllowedOperationsResponse>("/cad/allowed-operations");
}

export function validateCadPlan(request: unknown) {
  return apiRequest<CadPlanValidationResponse>("/cad/validate-plan", {
    method: "POST",
    body: request,
  });
}
