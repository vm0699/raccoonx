import { apiRequest } from "./apiClient";
import type { VaultStatusResponse } from "../types/memory";

export function getVaultStatus(userId: string) {
  return apiRequest<VaultStatusResponse>(
    `/memory/vault/status?user_id=${encodeURIComponent(userId)}`,
  );
}
