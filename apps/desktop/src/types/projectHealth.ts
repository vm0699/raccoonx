export type ProjectHealthCheck = {
  id: string;
  status: "ok" | "warning" | "broken" | "healthy";
  message: string;
};

export type ProjectHealthResponse = {
  project_id: string;
  status: "healthy" | "warning" | "broken";
  checks: ProjectHealthCheck[];
  missing_files: string[];
  stale_items: string[];
  repairable: boolean;
  recommended_actions: string[];
};

export type ProjectRepairResponse = {
  status: string;
  actions: string[];
  warnings: string[];
};
