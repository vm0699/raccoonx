import Card from "../ui/Card";
import type { DesignOption } from "../../types/designOption";
import PrimitivePreviewCanvas from "../viewer/PrimitivePreviewCanvas";

type PreviewPanelProps = {
  selectedOption: DesignOption | null;
};

function PreviewPanel({ selectedOption }: PreviewPanelProps) {
  return (
    <Card className="preview-panel">
      {selectedOption ? (
        <div className="selected-preview-layout">
          <div className="selected-preview-header">
            <div>
              <span className="section-kicker">Concept preview selected</span>
              <h2>{selectedOption.name}</h2>
            </div>
            <span className="preview-status">CAD plan generation starts in Phase 7.</span>
          </div>
          <PrimitivePreviewCanvas label={selectedOption.name} preview={selectedOption.preview} />
        </div>
      ) : (
        <>
          <div className="preview-grid" aria-hidden="true" />
          <div className="preview-placeholder">
            <span>3D preview will appear here</span>
          </div>
        </>
      )}
    </Card>
  );
}

export default PreviewPanel;
