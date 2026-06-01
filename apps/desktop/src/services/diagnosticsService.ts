import { apiRequest } from "./apiClient";
import type { AppDiagnosticsResponse } from "../types/diagnostics";

export function getAppDiagnostics(userId: string) {
  return apiRequest<AppDiagnosticsResponse>(
    `/diagnostics/app?user_id=${encodeURIComponent(userId)}`,
  );
}
