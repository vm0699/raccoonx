import type { ExportStatusResponse } from "./export";

export type CadGenerationRunResponse = {
  status: string;
  outputs: ExportStatusResponse["exports"];
  message: string;
};
