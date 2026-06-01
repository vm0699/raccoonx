export type ProjectLogResponse = {
  project_id: string;
  kind: string;
  lines: string[];
  line_count: number;
  truncated: boolean;
  warning?: string | null;
};

export type ProjectLogSummaryResponse = {
  project_id: string;
  generation_log_exists: boolean;
  error_log_exists: boolean;
  error_count_estimate: number;
  last_generation_event: string | null;
  last_error_event: string | null;
};
