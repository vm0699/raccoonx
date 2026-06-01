import type { TrainingManifestResponse } from "../../types/learning";

type TrainingDataPanelProps = {
  manifest: TrainingManifestResponse["manifest"] | null;
};

function TrainingDataPanel({ manifest }: TrainingDataPanelProps) {
  const datasets = manifest?.datasets ? Object.entries(manifest.datasets) : [];
  return (
    <div className="learning-subpanel">
      <strong>Training datasets</strong>
      {datasets.length > 0 ? (
        <div className="learning-dataset-list">
          {datasets.slice(0, 7).map(([name, dataset]) => (
            <span key={name}>
              {name}: {dataset.count}
            </span>
          ))}
        </div>
      ) : (
        <span className="muted-line">No dataset manifest yet.</span>
      )}
    </div>
  );
}

export default TrainingDataPanel;
