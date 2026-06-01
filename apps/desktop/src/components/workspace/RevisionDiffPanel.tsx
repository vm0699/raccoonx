import type { RevisionSummary } from "../../types/revision";

type RevisionDiffPanelProps = {
  revision: RevisionSummary | null;
};

function RevisionDiffPanel({ revision }: RevisionDiffPanelProps) {
  if (!revision) {
    return <div className="compact-empty-state">Select a revision to inspect it.</div>;
  }

  return (
    <div className="revision-diff-panel">
      <strong>{revision.id}</strong>
      <span>{revision.reason}</span>
      <span>{revision.path}</span>
    </div>
  );
}

export default RevisionDiffPanel;
