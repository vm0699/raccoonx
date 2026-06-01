import type { ExportStatusResponse } from "./export";

export type RevisionSummary = {
  id: string;
  created_at: string;
  reason: string;
  path: string;
  has_step: boolean;
  has_stl: boolean;
};

export type RevisionListResponse = {
  project_id: string;
  revisions: RevisionSummary[];
};

export type RevisionDetailResponse = {
  project_id: string;
  revision: Record<string, unknown>;
};

export type RevisionRestoreResponse = {
  status: string;
  project_id: string;
  restored_revision_id: string;
  snapshot_revision_id: string;
  outputs: ExportStatusResponse["exports"];
};
