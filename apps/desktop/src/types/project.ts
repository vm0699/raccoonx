export type ProjectStorageInfo = {
  mode: string;
  metadata_store: string;
  file_store: string;
  relative_root?: string | null;
};

export type ProjectFileRefs = {
  original_prompt: string;
  clarification_qa: string;
  image_to_prompt: string;
  cad_plan: string;
  freecad_script: string;
  fcstd: string;
  step: string;
  stl: string;
  generation_log: string;
  error_log: string;
};

export type ProjectCadState = {
  has_plan: boolean;
  has_script: boolean;
  has_step: boolean;
  has_stl: boolean;
};

export type ProjectSummary = {
  id: string;
  name: string;
  status: string;
  created_at: string;
  updated_at: string;
  path: string;
  storage: ProjectStorageInfo;
};

export type ProjectMetadata = ProjectSummary & {
  user_id: string;
  source: string;
  current_phase: string;
  file_refs: ProjectFileRefs;
  cad: ProjectCadState;
};

export type ProjectListResponse = {
  projects: ProjectSummary[];
};

export type ProjectResponse = {
  project: ProjectMetadata;
};

export type ProjectCreateRequest = {
  user_id: string;
  name: string;
  source: string;
};
