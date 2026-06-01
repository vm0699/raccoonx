import { apiRequest } from "./apiClient";
import type { AuthResponse } from "../types/auth";

export function localLogin(displayName = "Local Test User") {
  return apiRequest<AuthResponse>("/auth/local-login", {
    method: "POST",
    body: { display_name: displayName },
  });
}

export function getLocalUser() {
  return apiRequest<AuthResponse>("/auth/local-user");
}
