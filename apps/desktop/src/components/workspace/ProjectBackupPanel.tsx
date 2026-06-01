import { useState } from "react";
import { createProjectBackup, createProjectExportBundle } from "../../services/backupService";
import Alert from "../ui/Alert";
import Button from "../ui/Button";
import Card from "../ui/Card";

type ProjectBackupPanelProps = {
  onHistory: (message: string) => void;
  projectId: string;
  userId: string;
};

function ProjectBackupPanel({ onHistory, projectId, userId }: ProjectBackupPanelProps) {
  const [isWorking, setIsWorking] = useState(false);
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const backup = async () => {
    setIsWorking(true);
    setError(null);
    try {
      const response = await createProjectBackup(projectId, userId);
      setMessage(`Backup created: ${response.backup_path}`);
      onHistory("Project backup created.");
    } catch (backupError) {
      setError(backupError instanceof Error ? backupError.message : "Unable to create backup.");
    } finally {
      setIsWorking(false);
    }
  };

  const bundle = async () => {
    setIsWorking(true);
    setError(null);
    try {
      const response = await createProjectExportBundle(projectId, userId);
      setMessage(`Export bundle created: ${response.bundle_path}`);
      onHistory("Project export bundle created.");
    } catch (bundleError) {
      setError(bundleError instanceof Error ? bundleError.message : "Unable to create export bundle.");
    } finally {
      setIsWorking(false);
    }
  };

  return (
    <Card className="project-backup-panel">
      <div>
        <span className="section-kicker">Backup</span>
        <h3>Local project export</h3>
      </div>
      <div className="learning-actions">
        <Button disabled={isWorking} onClick={backup}>Create Project Backup</Button>
        <Button disabled={isWorking} onClick={bundle} variant="secondary">Create Export Bundle</Button>
      </div>
      {message ? <Alert tone="success">{message}</Alert> : null}
      {error ? <Alert tone="error">{error}</Alert> : null}
    </Card>
  );
}

export default ProjectBackupPanel;
