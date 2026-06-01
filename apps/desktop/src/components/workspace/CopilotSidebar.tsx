import { useEffect, useState } from "react";
import Button from "../ui/Button";
import Card from "../ui/Card";
import { generateClarifications } from "../../services/aiService";
import { savePrompt } from "../../services/promptSessionService";
import type { ClarificationQuestion } from "../../types/clarification";
import type { ProjectMetadata, ProjectSummary } from "../../types/project";
import type { PromptSession } from "../../types/promptSession";
import type { WorkspaceMode } from "../../App";
import SketchUploadPanel from "./SketchUploadPanel";
import AiEditPanel from "./AiEditPanel";
import type { ExportStatusResponse } from "../../types/export";

const modes = [
  "Generate",
  "Edit",
  "Explain",
  "Fix",
  "DFM Check",
  "Export",
  "Sketch Convert",
];

type CopilotSidebarProps = {
  activeMode: WorkspaceMode;
  initialPrompt: string;
  onClarificationsGenerated: (questions: ClarificationQuestion[]) => void;
  onHistory: (message: string) => void;
  onImagePromptAccepted: (prompt: string) => void;
  onModeChange: (mode: WorkspaceMode) => void;
  onPromptSaved: (session: PromptSession, message: string) => void;
  onExportsUpdated: (outputs: ExportStatusResponse["exports"]) => void;
  onRevisionCreated: () => void;
  project: ProjectMetadata | ProjectSummary;
  templateId: string | null;
  userId: string;
};

function CopilotSidebar({
  activeMode,
  initialPrompt,
  onClarificationsGenerated,
  onHistory,
  onImagePromptAccepted,
  onModeChange,
  onPromptSaved,
  onExportsUpdated,
  onRevisionCreated,
  project,
  templateId,
  userId,
}: CopilotSidebarProps) {
  const [prompt, setPrompt] = useState(initialPrompt);
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isSaving, setIsSaving] = useState(false);
  const [phaseLabel, setPhaseLabel] = useState("Save prompt");

  useEffect(() => {
    setPrompt(initialPrompt);
  }, [initialPrompt]);

  const handleStartClarification = async () => {
    if (!prompt.trim()) {
      setError("Enter a prompt before starting clarification.");
      setMessage(null);
      return;
    }

    setIsSaving(true);
    setPhaseLabel("Saving prompt...");
    setError(null);
    setMessage(null);
    try {
      const response = await savePrompt(project.id, {
        user_id: userId,
        prompt,
        source: templateId ? "template" : "text",
        template_id: templateId,
      });
      onPromptSaved(response.session, "Prompt saved locally.");
      setPhaseLabel("Generating clarification questions...");
      const clarificationResponse = await generateClarifications(project.id, userId);
      onClarificationsGenerated(clarificationResponse.clarification.questions);
      setMessage("AI clarification questions generated.");
      onPromptSaved(response.session, "AI clarification questions generated.");
    } catch (saveError) {
      setError(
        saveError instanceof Error
          ? saveError.message
          : "Backend is not running. Start FastAPI on http://localhost:8000 and try again.",
      );
    } finally {
      setIsSaving(false);
      setPhaseLabel("Save prompt");
    }
  };

  return (
    <aside className="copilot-sidebar" aria-label="AI Copilot">
      <Card className="copilot-card">
        <div className="section-heading">
          <span className="section-kicker">Assistant</span>
          <h2>AI Copilot</h2>
        </div>

        <div className="mode-grid" aria-label="Copilot modes">
          {modes.map((mode, index) => (
            <button
              className={
                (activeMode === "generate" && index === 0) ||
                (activeMode === "edit" && mode === "Edit") ||
                (activeMode === "sketch" && mode === "Sketch Convert")
                  ? "mode-button mode-button-active"
                  : "mode-button"
              }
              key={mode}
              onClick={() => {
                if (mode === "Sketch Convert") {
                  onModeChange("sketch");
                } else if (mode === "Edit") {
                  onModeChange("edit");
                } else if (mode === "Generate") {
                  onModeChange("generate");
                }
              }}
              type="button"
            >
              {mode}
            </button>
          ))}
        </div>

        {activeMode === "sketch" ? (
          <SketchUploadPanel
            onAccepted={(acceptedPrompt) => {
              setPrompt(acceptedPrompt);
              onImagePromptAccepted(acceptedPrompt);
              setMessage("Image prompt saved. Start clarification when ready.");
              setError(null);
            }}
            onHistory={onHistory}
            projectId={project.id}
            userId={userId}
          />
        ) : activeMode === "edit" ? (
          <AiEditPanel
            onExportsUpdated={onExportsUpdated}
            onHistory={onHistory}
            onRevisionCreated={onRevisionCreated}
            projectId={project.id}
            userId={userId}
          />
        ) : (
          <>
            <label className="prompt-label" htmlFor="cad-prompt">
              Prompt
            </label>
            <textarea
              id="cad-prompt"
              onChange={(event) => setPrompt(event.target.value)}
              placeholder="Describe the CAD model you want to create..."
              rows={7}
              value={prompt}
            />

            <Button disabled={isSaving} onClick={handleStartClarification}>
              {isSaving ? phaseLabel : "Start Clarification"}
            </Button>

            {message ? <div className="placeholder-message">{message}</div> : null}
            {error ? <div className="error-message">{error}</div> : null}
          </>
        )}
      </Card>
    </aside>
  );
}

export default CopilotSidebar;
