import { useEffect, useState } from "react";
import {
  buildLearningMemory,
  exportLearningBundle,
  getLearningStatus,
  getTrainingManifest,
} from "../../services/learningService";
import { getVaultStatus } from "../../services/memoryService";
import type {
  LearningBuildOutputs,
  LearningStatusResponse,
  TrainingManifestResponse,
} from "../../types/learning";
import type { VaultStatusResponse } from "../../types/memory";
import Button from "../ui/Button";
import Card from "../ui/Card";
import ObsidianVaultPanel from "./ObsidianVaultPanel";
import TrainingDataPanel from "./TrainingDataPanel";

type LearningMemoryPanelProps = {
  onHistory: (message: string) => void;
  projectId: string;
  userId: string;
};

function LearningMemoryPanel({ onHistory, projectId, userId }: LearningMemoryPanelProps) {
  const [status, setStatus] = useState<LearningStatusResponse | null>(null);
  const [manifest, setManifest] = useState<TrainingManifestResponse["manifest"] | null>(null);
  const [vault, setVault] = useState<VaultStatusResponse | null>(null);
  const [outputs, setOutputs] = useState<LearningBuildOutputs | null>(null);
  const [bundlePath, setBundlePath] = useState<string | null>(null);
  const [isBuilding, setIsBuilding] = useState(false);
  const [isBundling, setIsBundling] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const refreshStatus = async () => {
    const [nextStatus, nextManifest, nextVault] = await Promise.all([
      getLearningStatus(projectId, userId),
      getTrainingManifest(),
      getVaultStatus(userId),
    ]);
    setStatus(nextStatus);
    setManifest(nextManifest.manifest);
    setVault(nextVault);
  };

  useEffect(() => {
    refreshStatus().catch(() => {
      setStatus(null);
      setManifest(null);
      setVault(null);
    });
  }, [projectId, userId]);

  const handleBuild = async () => {
    setIsBuilding(true);
    setError(null);
    setBundlePath(null);
    onHistory("Building local learning memory for this project.");
    try {
      const response = await buildLearningMemory(projectId, userId);
      setOutputs(response.outputs);
      await refreshStatus();
      onHistory("Learning memory built. Training data and Obsidian notes are ready.");
    } catch (buildError) {
      const message =
        buildError instanceof Error ? buildError.message : "Unable to build learning memory.";
      setError(message);
      onHistory("Learning memory build failed. Check project logs.");
    } finally {
      setIsBuilding(false);
    }
  };

  const handleBundle = async () => {
    setIsBundling(true);
    setError(null);
    try {
      const response = await exportLearningBundle(userId);
      setBundlePath(response.bundle_path);
      onHistory("Local learning export bundle created.");
    } catch (bundleError) {
      setError(
        bundleError instanceof Error ? bundleError.message : "Unable to create learning bundle.",
      );
    } finally {
      setIsBundling(false);
    }
  };

  return (
    <Card className="learning-memory-panel">
      <div className="learning-panel-header">
        <div>
          <span className="section-kicker">Learning memory</span>
          <h3>Project data capture</h3>
        </div>
        <div className="learning-actions">
          <Button disabled={isBuilding} onClick={handleBuild}>
            {isBuilding
              ? "Building..."
              : status?.has_training_example
                ? "Rebuild Learning Memory"
                : "Build Learning Memory"}
          </Button>
          <Button disabled={isBundling} onClick={handleBundle} variant="secondary">
            {isBundling ? "Bundling..." : "Export Bundle"}
          </Button>
        </div>
      </div>
      <div className="learning-status-grid">
        <span>Training example: {status?.has_training_example ? "Ready" : "Not built"}</span>
        <span>Retrieval index: {status?.has_retrieval_index ? "Ready" : "Not built"}</span>
        <span>Obsidian notes: {status?.has_obsidian_notes ? "Ready" : "Not built"}</span>
        <span>
          Global datasets:{" "}
          {status?.learning_memory_stale
            ? "Stale"
            : status?.global_datasets_updated
              ? "Updated"
              : "Not updated"}
        </span>
      </div>
      {status?.learning_memory_stale ? (
        <div className="viewer-warning-block">
          Project changed. Rebuild learning memory to capture the latest revision.
        </div>
      ) : null}
      <div className="learning-panel-grid">
        <TrainingDataPanel manifest={manifest} />
        <ObsidianVaultPanel vault={vault} />
      </div>
      {outputs ? (
        <div className="learning-outputs">
          <strong>Latest outputs</strong>
          <span>{outputs.training_example}</span>
          <span>{outputs.retrieval_index}</span>
          <span>{outputs.obsidian_project_folder}</span>
        </div>
      ) : null}
      {bundlePath ? (
        <div className="placeholder-message">Learning bundle created at {bundlePath}</div>
      ) : null}
      {error ? <div className="error-message">{error}</div> : null}
    </Card>
  );
}

export default LearningMemoryPanel;
