import Button from "../ui/Button";
import Badge from "../ui/Badge";
import type { ProjectMetadata, ProjectSummary } from "../../types/project";

type WorkspaceTopBarProps = {
  freeCadAvailable: boolean;
  onBackToDashboard: () => void;
  project: ProjectMetadata | ProjectSummary;
};

function WorkspaceTopBar({ freeCadAvailable, onBackToDashboard, project }: WorkspaceTopBarProps) {
  return (
    <header className="workspace-top-bar">
      <div className="workspace-title-group">
        <Button variant="ghost" onClick={onBackToDashboard}>
          Back to Dashboard
        </Button>
        <div>
          <strong>{project.name}</strong>
          <span>Saved locally - {project.status}</span>
        </div>
      </div>
      <div className="workspace-status-group">
        <Badge tone="soft">Storage: Local filesystem</Badge>
        <Badge tone={freeCadAvailable ? "soft" : "warning"}>
          {freeCadAvailable ? "FreeCAD connected" : "FreeCAD not connected"}
        </Badge>
        <Button variant="secondary" disabled>
          Export
        </Button>
      </div>
    </header>
  );
}

export default WorkspaceTopBar;
