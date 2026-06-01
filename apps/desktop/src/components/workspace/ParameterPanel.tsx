import Card from "../ui/Card";
import type { ExportStatusResponse } from "../../types/export";

const rows = [
  ["Width", "-"],
  ["Height", "-"],
  ["Thickness", "-"],
  ["Material", "-"],
  ["Export", "STEP/STL"],
];

type ParameterPanelProps = {
  allowedOperations: string[];
  exportStatus: ExportStatusResponse | null;
};

function ParameterPanel({ allowedOperations, exportStatus }: ParameterPanelProps) {
  const operationPreview =
    allowedOperations.length > 0
      ? allowedOperations.slice(0, 6).join(", ")
      : "Loading operation whitelist...";

  return (
    <Card className="workspace-panel">
      <h3>Parameters</h3>
      <div className="parameter-list">
        {rows.map(([label, value]) => (
          <div className="parameter-row" key={label}>
            <span>{label}</span>
            <strong>{value}</strong>
          </div>
        ))}
      </div>
      <div className="panel-note">
        MVP CAD operations ready: {operationPreview}
        {allowedOperations.length > 6 ? "..." : ""}
      </div>
      <div className="export-status-list">
        <span>FCStd: {exportStatus?.exports.fcstd.available ? "Generated" : "Not generated"}</span>
        <span>STEP: {exportStatus?.exports.step.available ? "Generated" : "Not generated"}</span>
        <span>STL: {exportStatus?.exports.stl.available ? "Generated" : "Not generated"}</span>
        {exportStatus?.exports.step.path ? <small>{exportStatus.exports.step.path}</small> : null}
        {exportStatus?.exports.stl.path ? <small>{exportStatus.exports.stl.path}</small> : null}
      </div>
    </Card>
  );
}

export default ParameterPanel;
