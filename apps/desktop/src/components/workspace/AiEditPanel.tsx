import { useState } from "react";
import { applyCadEdit, interpretCadEdit } from "../../services/cadEditingService";
import type { CadEditInterpretResponse } from "../../types/cadEdit";
import type { ExportStatusResponse } from "../../types/export";
import Button from "../ui/Button";

type AiEditPanelProps = {
  onExportsUpdated: (outputs: ExportStatusResponse["exports"]) => void;
  onHistory: (message: string) => void;
  onRevisionCreated: () => void;
  projectId: string;
  userId: string;
};

function AiEditPanel({
  onExportsUpdated,
  onHistory,
  onRevisionCreated,
  projectId,
  userId,
}: AiEditPanelProps) {
  const [editRequest, setEditRequest] = useState("");
  const [interpretation, setInterpretation] = useState<CadEditInterpretResponse | null>(null);
  const [isInterpreting, setIsInterpreting] = useState(false);
  const [isApplying, setIsApplying] = useState(false);
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleInterpret = async () => {
    if (!editRequest.trim()) {
      setError("Describe what to change before interpreting an edit.");
      return;
    }
    setIsInterpreting(true);
    setError(null);
    setMessage(null);
    try {
      const response = await interpretCadEdit(projectId, userId, editRequest);
      setInterpretation(response);
      setMessage(response.clarification_needed ? "Clarification needed before applying." : response.summary);
      onHistory("AI edit interpreted. Review the patch before applying.");
    } catch (interpretError) {
      setError(interpretError instanceof Error ? interpretError.message : "Unable to interpret edit.");
      onHistory("AI edit interpretation failed.");
    } finally {
      setIsInterpreting(false);
    }
  };

  const handleApply = async () => {
    if (!interpretation?.patch) {
      return;
    }
    setIsApplying(true);
    setError(null);
    setMessage("Applying edit and regenerating CAD...");
    try {
      const response = await applyCadEdit(projectId, userId, editRequest, interpretation.patch);
      if (response.outputs) {
        onExportsUpdated(response.outputs);
      }
      onRevisionCreated();
      setMessage(`${response.summary} Revision ${response.revision.id} created.`);
      onHistory("AI edit applied. CAD regenerated and learning memory marked stale.");
    } catch (applyError) {
      setError(applyError instanceof Error ? applyError.message : "Unable to apply edit.");
      onHistory("AI edit apply failed. Active CAD was not overwritten.");
    } finally {
      setIsApplying(false);
    }
  };

  return (
    <div className="ai-edit-panel">
      <label className="prompt-label" htmlFor="ai-edit-request">
        Edit request
      </label>
      <textarea
        id="ai-edit-request"
        onChange={(event) => setEditRequest(event.target.value)}
        placeholder="Describe what to change..."
        rows={5}
        value={editRequest}
      />
      <Button disabled={isInterpreting} onClick={handleInterpret}>
        {isInterpreting ? "Interpreting..." : "Interpret Edit"}
      </Button>
      {interpretation ? (
        <div className="edit-patch-preview">
          <strong>{interpretation.summary}</strong>
          {interpretation.questions.length > 0 ? (
            <ul>
              {interpretation.questions.map((question) => (
                <li key={question}>{question}</li>
              ))}
            </ul>
          ) : null}
          {interpretation.patch ? (
            <pre>{JSON.stringify(interpretation.patch, null, 2)}</pre>
          ) : null}
          <Button
            disabled={isApplying || !interpretation.patch}
            onClick={handleApply}
            variant="secondary"
          >
            {isApplying ? "Applying..." : "Apply & Regenerate"}
          </Button>
        </div>
      ) : null}
      {message ? <div className="placeholder-message">{message}</div> : null}
      {error ? <div className="error-message">{error}</div> : null}
    </div>
  );
}

export default AiEditPanel;
