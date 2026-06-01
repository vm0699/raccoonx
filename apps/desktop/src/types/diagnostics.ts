export type CheckStatus = "ok" | "warning" | "error";

export type DiagnosticCheck = {
  status: CheckStatus;
  message: string;
  details: Record<string, unknown>;
};

export type AppDiagnosticsResponse = {
  status: CheckStatus;
  checks: Record<string, DiagnosticCheck>;
  recommended_actions: string[];
};
