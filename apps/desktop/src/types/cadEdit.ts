import type { ExportStatusResponse } from "./export";

export type CadPlanPatch = {
  type: "cad_plan_patch";
  operations: Array<Record<string, unknown>>;
};

export type CadEditInterpretResponse = {
  clarification_needed: boolean;
  questions: string[];
  patch: CadPlanPatch | null;
  summary: string;
  warnings: string[];
  requires_confirmation: boolean;
};

export type CadEditApplyResponse = {
  status: string;
  summary: string;
  revision: {
    id: string;
    path: string;
  };
  outputs: ExportStatusResponse["exports"] | null;
};
