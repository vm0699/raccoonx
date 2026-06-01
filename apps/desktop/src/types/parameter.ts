import type { ExportStatusResponse } from "./export";

export type EditableParameter = {
  id: string;
  label: string;
  value: string | number | boolean;
  unit: string | null;
  type: "number" | "boolean" | "text";
  min: number | null;
  max: number | null;
  source: string;
  editable: boolean;
};

export type EditableParametersResponse = {
  project_id: string;
  parameters: EditableParameter[];
};

export type ParameterUpdateResponse = {
  status: string;
  project_id: string;
  revision: {
    id: string;
    path: string;
  };
  updated_parameters: Record<string, string | number | boolean>;
  regenerated: boolean;
  outputs: ExportStatusResponse["exports"] | null;
};
