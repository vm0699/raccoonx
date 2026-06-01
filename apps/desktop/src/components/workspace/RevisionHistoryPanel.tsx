import { useEffect, useState } from "react";
import { listRevisions, restoreRevision } from "../../services/revisionService";
import type { ExportStatusResponse } from "../../types/export";
import type { RevisionSummary } from "../../types/revision";
import Button from "../ui/Button";
import Card from "../ui/Card";
import RevisionDiffPanel from "./RevisionDiffPanel";

type RevisionHistoryPanelProps = {
  onExportsUpdated: (outputs: ExportStatusResponse["exports"]) => void;
  onHistory: (message: string) => void;
  projectId: string;
  refreshKey: number;
  userId: string;
};

function RevisionHistoryPanel({
  onExportsUpdated,
  onHistory,
  projectId,
  refreshKey,
  userId,
}: RevisionHistoryPanelProps) {
  const [revisions, setRevisions] = useState<RevisionSummary[]>([]);
  const [selectedRevision, setSelectedRevision] = useState<RevisionSummary | null>(null);
  const [isRestoring, setIsRestoring] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    listRevisions(projectId, userId)
      .then((response) => {
        setRevisions(response.revisions);
        setSelectedRevision(response.revisions[0] ?? null);
      })
      .catch(() => {
        setRevisions([]);
        setSelectedRevision(null);
      });
  }, [projectId, userId, refreshKey]);

  const handleRestore = async (revision: RevisionSummary) => {
    setIsRestoring(revision.id);
    setError(null);
    onHistory(`Restoring revision ${revision.id}.`);
    try {
      const response = await restoreRevision(projectId, revision.id, userId);
      onExportsUpdated(response.outputs);
      onHistory(`Revision ${revision.id} restored. Snapshot ${response.snapshot_revision_id} saved.`);
    } catch (restoreError) {
      setError(restoreError instanceof Error ? restoreError.message : "Unable to restore revision.");
      onHistory("Revision restore failed.");
    } finally {
      setIsRestoring(null);
    }
  };

  return (
    <Card className="revision-history-panel">
      <div>
        <span className="section-kicker">Revision history</span>
        <h3>CAD snapshots</h3>
      </div>
      {revisions.length > 0 ? (
        <div className="revision-list">
          {revisions.map((revision) => (
            <div
              className="revision-row"
              key={revision.id}
              onClick={() => setSelectedRevision(revision)}
              role="button"
              tabIndex={0}
            >
              <span>
                <strong>{revision.id}</strong>
                <small>{revision.reason}</small>
              </span>
              <span>{revision.has_step ? "STEP" : "No STEP"} / {revision.has_stl ? "STL" : "No STL"}</span>
              <Button
                disabled={isRestoring === revision.id}
                onClick={(event) => {
                  event.stopPropagation();
                  void handleRestore(revision);
                }}
                variant="secondary"
              >
                {isRestoring === revision.id ? "Restoring..." : "Restore"}
              </Button>
            </div>
          ))}
        </div>
      ) : (
        <div className="compact-empty-state">No revisions yet. Edits create snapshots first.</div>
      )}
      <RevisionDiffPanel revision={selectedRevision} />
      {error ? <div className="error-message">{error}</div> : null}
    </Card>
  );
}

export default RevisionHistoryPanel;
