import { apiRequest } from "./apiClient";
import type { SettingsUpdateRequest, UserSettings } from "../types/settings";

export function getSettings(userId: string) {
  return apiRequest<UserSettings>(`/settings/${encodeURIComponent(userId)}`);
}

export function updateSettings(userId: string, request: SettingsUpdateRequest) {
  return apiRequest<UserSettings>(`/settings/${encodeURIComponent(userId)}`, {
    method: "PATCH",
    body: request,
  });
}
