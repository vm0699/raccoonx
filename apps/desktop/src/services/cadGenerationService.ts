import { apiRequest } from "./apiClient";
import type { CadGenerationRunResponse } from "../types/cadGeneration";

export function generateAndRunCadModel(projectId: string, userId: string) {
  return apiRequest<CadGenerationRunResponse>(
    `/cad-generation/projects/${encodeURIComponent(projectId)}/generate-and-run`,
    {
      method: "POST",
      body: {
        user_id: userId,
        export_formats: ["STEP", "STL"],
      },
    },
  );
}
