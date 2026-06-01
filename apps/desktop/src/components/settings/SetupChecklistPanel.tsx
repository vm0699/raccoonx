import type { AppDiagnosticsResponse } from "../../types/diagnostics";

type SetupChecklistPanelProps = {
  diagnostics: AppDiagnosticsResponse | null;
};

function SetupChecklistPanel({ diagnostics }: SetupChecklistPanelProps) {
  const checks = diagnostics?.checks ? Object.entries(diagnostics.checks) : [];
  return (
    <div className="setup-checklist">
      {checks.map(([id, check]) => (
        <div className={`setup-check setup-check-${check.status}`} key={id}>
          <strong>{id.replace("_", " ")}</strong>
          <span>{check.message}</span>
        </div>
      ))}
    </div>
  );
}

export default SetupChecklistPanel;
