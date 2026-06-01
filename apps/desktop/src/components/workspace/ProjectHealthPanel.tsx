import { useEffect, useState } from "react";
import { getProjectHealth, repairProject } from "../../services/projectHealthService";
import type { ProjectHealthResponse } from "../../types/projectHealth";
import Alert from "../ui/Alert";
import Button from "../ui/Button";
import Card from "../ui/Card";
import Spinner from "../ui/Spinner";

type ProjectHealthPanelProps = {
  onHistory: (message: string) => void;
  projectId: string;
  userId: string;
};

function ProjectHealthPanel({ onHistory, projectId, userId }: ProjectHealthPanelProps) {
  const [health, setHealth] = useState<ProjectHealthResponse | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const refresh = async () => {
    setIsLoading(true);
    setError(null);
    try {
      setHealth(await getProjectHealth(projectId, userId));
    } catch (loadError) {
      setError(loadError instanceof Error ? loadError.message : "Unable to load project health.");
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    void refresh();
  }, [projectId, userId]);

  const repair = async () => {
    setIsLoading(true);
    setError(null);
    try {
      const response = await repairProject(projectId, userId);
      setMessage(response.actions.length ? response.actions.join(" ") : "No safe repair actions were needed.");
      onHistory("Project repair completed.");
      await refresh();
    } catch (repairError) {
      setError(repairError instanceof Error ? repairError.message : "Unable to repair project.");
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <Card className="project-health-panel">
      <div className="learning-panel-header">
        <div>
          <span className="section-kicker">Project health</span>
          <h3>{health?.status ?? "Checking"}</h3>
        </div>
        <div className="learning-actions">
          <Button disabled={isLoading} onClick={refresh} variant="secondary">Refresh Health</Button>
          <Button disabled={isLoading} onClick={repair}>Repair Safe Issues</Button>
        </div>
      </div>
      {isLoading ? <Spinner label="Checking project..." /> : null}
      {health?.stale_items.includes("learning_memory") ? (
        <Alert tone="warning">Learning memory is stale. Rebuild learning memory to capture latest revision.</Alert>
      ) : null}
      {health?.missing_files.length ? <Alert tone="error">Missing: {health.missing_files.join(", ")}</Alert> : null}
      {message ? <Alert tone="success">{message}</Alert> : null}
      {error ? <Alert tone="error">{error}</Alert> : null}
      <div className="health-check-list">
        {health?.checks.slice(0, 10).map((check) => (
          <span className={`health-check health-check-${check.status}`} key={check.id}>{check.message}</span>
        ))}
      </div>
    </Card>
  );
}

export default ProjectHealthPanel;
