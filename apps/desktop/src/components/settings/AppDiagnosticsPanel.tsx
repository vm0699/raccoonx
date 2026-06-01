import { useEffect, useState } from "react";
import { getAppDiagnostics } from "../../services/diagnosticsService";
import type { AppDiagnosticsResponse } from "../../types/diagnostics";
import Alert from "../ui/Alert";
import Button from "../ui/Button";
import Card from "../ui/Card";
import Spinner from "../ui/Spinner";
import SetupChecklistPanel from "./SetupChecklistPanel";

type AppDiagnosticsPanelProps = {
  userId: string;
};

function AppDiagnosticsPanel({ userId }: AppDiagnosticsPanelProps) {
  const [diagnostics, setDiagnostics] = useState<AppDiagnosticsResponse | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const refresh = async () => {
    setIsLoading(true);
    setError(null);
    try {
      setDiagnostics(await getAppDiagnostics(userId));
    } catch (loadError) {
      setError(loadError instanceof Error ? loadError.message : "Unable to load diagnostics.");
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    void refresh();
  }, [userId]);

  return (
    <Card className="diagnostics-card">
      <div className="learning-panel-header">
        <div>
          <span className="section-kicker">Setup diagnostics</span>
          <h3>Local app health</h3>
        </div>
        <Button disabled={isLoading} onClick={refresh} variant="secondary">
          Refresh Diagnostics
        </Button>
      </div>
      {isLoading ? <Spinner label="Checking local setup..." /> : null}
      {error ? <Alert tone="error">{error}</Alert> : null}
      {diagnostics ? <SetupChecklistPanel diagnostics={diagnostics} /> : null}
      {diagnostics?.recommended_actions.length ? (
        <Alert tone="warning">{diagnostics.recommended_actions.join(" ")}</Alert>
      ) : null}
    </Card>
  );
}

export default AppDiagnosticsPanel;
