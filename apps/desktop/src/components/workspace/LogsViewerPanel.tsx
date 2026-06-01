import { useEffect, useState } from "react";
import { getProjectLog, getProjectLogSummary } from "../../services/logsService";
import type { ProjectLogResponse, ProjectLogSummaryResponse } from "../../types/logs";
import Alert from "../ui/Alert";
import Button from "../ui/Button";
import Card from "../ui/Card";
import Spinner from "../ui/Spinner";

type LogsViewerPanelProps = {
  projectId: string;
  userId: string;
};

function LogsViewerPanel({ projectId, userId }: LogsViewerPanelProps) {
  const [kind, setKind] = useState<"generation" | "errors">("generation");
  const [log, setLog] = useState<ProjectLogResponse | null>(null);
  const [summary, setSummary] = useState<ProjectLogSummaryResponse | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const refresh = async () => {
    setIsLoading(true);
    setError(null);
    try {
      const [nextLog, nextSummary] = await Promise.all([
        getProjectLog(projectId, userId, kind),
        getProjectLogSummary(projectId, userId),
      ]);
      setLog(nextLog);
      setSummary(nextSummary);
    } catch (loadError) {
      setError(loadError instanceof Error ? loadError.message : "Unable to read project logs.");
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    void refresh();
  }, [projectId, userId, kind]);

  return (
    <Card className="logs-viewer-panel">
      <div className="learning-panel-header">
        <div>
          <span className="section-kicker">Logs</span>
          <h3>{kind === "generation" ? "Generation log" : "Error log"}</h3>
        </div>
        <div className="learning-actions">
          <Button onClick={() => setKind("generation")} variant={kind === "generation" ? "primary" : "secondary"}>Generation</Button>
          <Button onClick={() => setKind("errors")} variant={kind === "errors" ? "primary" : "secondary"}>Errors</Button>
          <Button disabled={isLoading} onClick={refresh} variant="secondary">Refresh</Button>
        </div>
      </div>
      {isLoading ? <Spinner label="Reading logs..." /> : null}
      {summary ? <span className="muted-line">Estimated errors: {summary.error_count_estimate}</span> : null}
      {log?.warning ? <Alert tone="warning">{log.warning}</Alert> : null}
      {error ? <Alert tone="error">{error}</Alert> : null}
      <pre className="log-output">{log?.lines.length ? log.lines.join("\n") : "No log lines."}</pre>
    </Card>
  );
}

export default LogsViewerPanel;
