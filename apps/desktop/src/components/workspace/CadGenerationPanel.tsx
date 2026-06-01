import { useEffect, useState } from "react";
import { generateAndRunCadModel } from "../../services/cadGenerationService";
import { getFreeCadStatus, updateFreeCadPath } from "../../services/freecadService";
import type { ExportStatusResponse } from "../../types/export";
import type { FreeCadStatusResponse } from "../../types/freecad";
import Button from "../ui/Button";
import Card from "../ui/Card";

type CadGenerationPanelProps = {
  exportStatus: ExportStatusResponse | null;
  hasSelectedOption: boolean;
  onGenerated: (outputs: ExportStatusResponse["exports"]) => void;
  onHistory: (message: string) => void;
  projectId: string;
  userId: string;
};

function CadGenerationPanel({
  exportStatus,
  hasSelectedOption,
  onGenerated,
  onHistory,
  projectId,
  userId,
}: CadGenerationPanelProps) {
  const [freeCadStatus, setFreeCadStatus] = useState<FreeCadStatusResponse | null>(null);
  const [freeCadPath, setFreeCadPath] = useState("");
  const [isSavingPath, setIsSavingPath] = useState(false);
  const [isGenerating, setIsGenerating] = useState(false);
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    getFreeCadStatus(userId)
      .then((status) => {
        setFreeCadStatus(status);
        setFreeCadPath(status.path ?? "");
      })
      .catch(() => {
        setFreeCadStatus(null);
      });
  }, [userId]);

  const handleSavePath = async () => {
    setIsSavingPath(true);
    setError(null);
    try {
      const status = await updateFreeCadPath(userId, { freecad_path: freeCadPath });
      setFreeCadStatus(status);
      setMessage(status.message);
    } catch (saveError) {
      setError(saveError instanceof Error ? saveError.message : "Unable to save FreeCAD path.");
    } finally {
      setIsSavingPath(false);
    }
  };

  const handleGenerate = async () => {
    setIsGenerating(true);
    setError(null);
    setMessage("Generating CAD model with FreeCAD...");
    onHistory("Generating CAD model with FreeCAD...");
    try {
      const result = await generateAndRunCadModel(projectId, userId);
      onGenerated(result.outputs);
      setMessage(result.message);
      onHistory("CAD model generated successfully.");
    } catch (generateError) {
      const text =
        generateError instanceof Error
          ? generateError.message
          : "Unable to generate CAD model.";
      setError(
        text.includes("FreeCAD")
          ? "FreeCAD is not configured. Add the FreeCADCmd path in settings."
          : text,
      );
      onHistory("CAD generation failed. Check setup and logs.");
    } finally {
      setIsGenerating(false);
    }
  };

  return (
    <Card className="cad-generation-panel">
      <div>
        <span className="section-kicker">CAD generation</span>
        <h3>Generate real CAD files</h3>
      </div>
      <div className="cad-status-grid">
        <span>FreeCAD: {freeCadStatus?.available ? "Available" : "Not configured"}</span>
        <span>FCStd: {exportStatus?.exports.fcstd.available ? "Generated" : "Not generated"}</span>
        <span>STEP: {exportStatus?.exports.step.available ? "Generated" : "Not generated"}</span>
        <span>STL: {exportStatus?.exports.stl.available ? "Generated" : "Not generated"}</span>
      </div>
      <div className="freecad-path-row">
        <input
          onChange={(event) => setFreeCadPath(event.target.value)}
          placeholder="FreeCADCmd path"
          value={freeCadPath}
        />
        <Button disabled={isSavingPath} onClick={handleSavePath} variant="secondary">
          {isSavingPath ? "Saving..." : "Save Path"}
        </Button>
      </div>
      <Button disabled={!hasSelectedOption || isGenerating} onClick={handleGenerate}>
        {isGenerating ? "Generating CAD model..." : "Generate CAD Model"}
      </Button>
      {message ? <div className="placeholder-message">{message}</div> : null}
      {error ? <div className="error-message">{error}</div> : null}
    </Card>
  );
}

export default CadGenerationPanel;
