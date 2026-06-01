import Card from "../ui/Card";
import type { ProjectMetadata, ProjectSummary } from "../../types/project";

type ProjectHistoryPanelProps = {
  message: string;
  project: ProjectMetadata | ProjectSummary;
};

function ProjectHistoryPanel({ message, project }: ProjectHistoryPanelProps) {
  return (
    <Card className="workspace-panel">
      <h3>Project History</h3>
      <div className="history-item">
        <span>{message}</span>
        <small>{project.id}</small>
      </div>
    </Card>
  );
}

export default ProjectHistoryPanel;
