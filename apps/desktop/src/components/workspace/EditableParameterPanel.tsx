import { useEffect, useMemo, useState } from "react";
import {
  getEditableParameters,
  updateParametersAndRegenerate,
} from "../../services/cadEditingService";
import type { ExportStatusResponse } from "../../types/export";
import type { EditableParameter } from "../../types/parameter";
import Button from "../ui/Button";
import Card from "../ui/Card";

type EditableParameterPanelProps = {
  onExportsUpdated: (outputs: ExportStatusResponse["exports"]) => void;
  onHistory: (message: string) => void;
  onRevisionCreated: () => void;
  projectId: string;
  refreshKey: number;
  userId: string;
};

function EditableParameterPanel({
  onExportsUpdated,
  onHistory,
  onRevisionCreated,
  projectId,
  refreshKey,
  userId,
}: EditableParameterPanelProps) {
  const [parameters, setParameters] = useState<EditableParameter[]>([]);
  const [values, setValues] = useState<Record<string, string | number | boolean>>({});
  const [isLoading, setIsLoading] = useState(false);
  const [isSaving, setIsSaving] = useState(false);
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    setIsLoading(true);
    getEditableParameters(projectId, userId)
      .then((response) => {
        setParameters(response.parameters);
        setValues(
          Object.fromEntries(response.parameters.map((parameter) => [parameter.id, parameter.value])),
        );
        setError(null);
      })
      .catch((loadError) => {
        setParameters([]);
        setValues({});
        setError(
          loadError instanceof Error
            ? loadError.message
            : "Generate a CAD model first to edit parameters.",
        );
      })
      .finally(() => setIsLoading(false));
  }, [projectId, userId, refreshKey]);

  const changedValues = useMemo(() => {
    const updates: Record<string, string | number | boolean> = {};
    for (const parameter of parameters) {
      if (values[parameter.id] !== parameter.value) {
        updates[parameter.id] = values[parameter.id];
      }
    }
    return updates;
  }, [parameters, values]);

  const handleSave = async () => {
    if (Object.keys(changedValues).length === 0) {
      setMessage("No parameter changes to save.");
      return;
    }
    setIsSaving(true);
    setError(null);
    setMessage("Saving parameters and regenerating CAD...");
    onHistory("Parameter update started. Creating revision snapshot.");
    try {
      const response = await updateParametersAndRegenerate(projectId, userId, changedValues);
      if (response.outputs) {
        onExportsUpdated(response.outputs);
      }
      onRevisionCreated();
      setMessage(`Parameters updated. Revision ${response.revision.id} created.`);
      onHistory("Parameters updated. CAD regenerated and learning memory marked stale.");
    } catch (saveError) {
      setError(saveError instanceof Error ? saveError.message : "Unable to update parameters.");
      onHistory("Parameter update failed. Active CAD was not overwritten.");
    } finally {
      setIsSaving(false);
    }
  };

  return (
    <Card className="editable-parameter-panel">
      <div className="learning-panel-header">
        <div>
          <span className="section-kicker">Parametric edit</span>
          <h3>Editable CAD parameters</h3>
        </div>
        <Button disabled={isSaving || parameters.length === 0} onClick={handleSave}>
          {isSaving ? "Regenerating..." : "Save & Regenerate"}
        </Button>
      </div>
      {isLoading ? <div className="placeholder-message">Loading editable parameters...</div> : null}
      {parameters.length > 0 ? (
        <div className="editable-parameter-grid">
          {parameters.slice(0, 12).map((parameter) => (
            <label className="editable-parameter-field" key={parameter.id}>
              <span>
                {parameter.label}
                {parameter.unit ? <small>{parameter.unit}</small> : null}
              </span>
              {parameter.type === "boolean" ? (
                <select
                  value={String(values[parameter.id])}
                  onChange={(event) =>
                    setValues((current) => ({
                      ...current,
                      [parameter.id]: event.target.value === "true",
                    }))
                  }
                >
                  <option value="true">True</option>
                  <option value="false">False</option>
                </select>
              ) : (
                <input
                  min={parameter.min ?? undefined}
                  max={parameter.max ?? undefined}
                  type={parameter.type === "number" ? "number" : "text"}
                  value={String(values[parameter.id] ?? "")}
                  onChange={(event) =>
                    setValues((current) => ({
                      ...current,
                      [parameter.id]:
                        parameter.type === "number"
                          ? Number(event.target.value)
                          : event.target.value,
                    }))
                  }
                />
              )}
            </label>
          ))}
        </div>
      ) : null}
      {!isLoading && parameters.length === 0 ? (
        <div className="compact-empty-state">Generate a CAD model first to edit parameters.</div>
      ) : null}
      {message ? <div className="placeholder-message">{message}</div> : null}
      {error ? <div className="error-message">{error}</div> : null}
    </Card>
  );
}

export default EditableParameterPanel;
