export type LearningBuildRequest = {
  user_id: string;
  include_obsidian: boolean;
  include_global_datasets: boolean;
  include_retrieval_index: boolean;
};

export type LearningBuildOutputs = {
  training_example: string | null;
  training_example_markdown: string | null;
  learning_summary: string | null;
  user_feedback: string | null;
  retrieval_index: string | null;
  obsidian_project_folder: string | null;
  datasets_updated: string[];
};

export type LearningBuildResponse = {
  status: string;
  project_id: string;
  outputs: LearningBuildOutputs;
};

export type LearningStatusResponse = {
  project_id: string;
  has_training_example: boolean;
  has_retrieval_index: boolean;
  has_obsidian_notes: boolean;
  global_datasets_updated: boolean;
  learning_memory_stale: boolean;
  last_built_at: string | null;
};

export type TrainingManifestResponse = {
  manifest: {
    schema_version: string;
    updated_at?: string;
    datasets?: Record<string, { path: string; count: number; last_updated: string }>;
  };
};

export type LearningExportBundleResponse = {
  status: string;
  bundle_path: string;
};
