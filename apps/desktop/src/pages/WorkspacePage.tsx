import { useEffect, useState } from "react";
import WorkspaceTopBar from "../components/workspace/WorkspaceTopBar";
import AppShell from "../components/layout/AppShell";
import CopilotSidebar from "../components/workspace/CopilotSidebar";
import DesignOptionsPanel from "../components/workspace/DesignOptionsPanel";
import ParameterPanel from "../components/workspace/ParameterPanel";
import PreviewPanel from "../components/workspace/PreviewPanel";
import ProjectHistoryPanel from "../components/workspace/ProjectHistoryPanel";
import ClarificationForm from "../components/workspace/ClarificationForm";
import CadGenerationPanel from "../components/workspace/CadGenerationPanel";
import LearningMemoryPanel from "../components/workspace/LearningMemoryPanel";
import EditableParameterPanel from "../components/workspace/EditableParameterPanel";
import RevisionHistoryPanel from "../components/workspace/RevisionHistoryPanel";
import ProjectHealthPanel from "../components/workspace/ProjectHealthPanel";
import LogsViewerPanel from "../components/workspace/LogsViewerPanel";
import ProjectBackupPanel from "../components/workspace/ProjectBackupPanel";
import {
  generateDesignOptions,
  getDesignOptions,
  selectDesignOption,
  submitClarificationAnswers,
} from "../services/aiService";
import { getAllowedOperations } from "../services/cadService";
import { getExportStatus } from "../services/exportService";
import { getFreeCadStatus } from "../services/freecadService";
import type {
  ClarificationAnswer,
  ClarificationQuestion,
} from "../types/clarification";
import type { DesignOption } from "../types/designOption";
import type { ExportStatusResponse } from "../types/export";
import type { FreeCadStatusResponse } from "../types/freecad";
import type { ProjectMetadata, ProjectSummary } from "../types/project";
import type { PromptSession } from "../types/promptSession";
import type { Template } from "../types/template";
import type { WorkspaceMode } from "../App";

type WorkspacePageProps = {
  onBackToDashboard: () => void;
  project: ProjectMetadata | ProjectSummary;
  starterPrompt: string;
  template: Template | null;
  initialMode: WorkspaceMode;
  userId: string;
};

function WorkspacePage({
  onBackToDashboard,
  project,
  starterPrompt,
  template,
  initialMode,
  userId,
}: WorkspacePageProps) {
  const [historyMessage, setHistoryMessage] = useState(
    "Project created locally. Generation not started.",
  );
  const [allowedOperations, setAllowedOperations] = useState<string[]>([]);
  const [exportStatus, setExportStatus] = useState<ExportStatusResponse | null>(null);
  const [freeCadStatus, setFreeCadStatus] = useState<FreeCadStatusResponse | null>(null);
  const [clarificationQuestions, setClarificationQuestions] = useState<
    ClarificationQuestion[]
  >([]);
  const [showOptionGenerator, setShowOptionGenerator] = useState(false);
  const [designOptions, setDesignOptions] = useState<DesignOption[]>([]);
  const [selectedOptionId, setSelectedOptionId] = useState<string | null>(null);
  const [isSubmittingAnswers, setIsSubmittingAnswers] = useState(false);
  const [isGeneratingOptions, setIsGeneratingOptions] = useState(false);
  const [workspaceError, setWorkspaceError] = useState<string | null>(null);
  const [currentPrompt, setCurrentPrompt] = useState(starterPrompt);
  const [activeCopilotMode, setActiveCopilotMode] = useState<WorkspaceMode>(initialMode);
  const [revisionRefreshKey, setRevisionRefreshKey] = useState(0);
  const [parameterRefreshKey, setParameterRefreshKey] = useState(0);

  useEffect(() => {
    getAllowedOperations()
      .then((response) => setAllowedOperations(response.operations))
      .catch(() => setAllowedOperations([]));

    getExportStatus(project.id, userId)
      .then((response) => setExportStatus(response))
      .catch(() => setExportStatus(null));

    getFreeCadStatus(userId)
      .then((response) => setFreeCadStatus(response))
      .catch(() => setFreeCadStatus(null));

    getDesignOptions(project.id, userId)
      .then((response) => {
        setDesignOptions(response.options);
        if (response.selected_option) {
          setSelectedOptionId(response.selected_option.id);
          setHistoryMessage("Design option selected. Ready for CAD plan generation.");
        }
      })
      .catch(() => {
        setDesignOptions([]);
        setSelectedOptionId(null);
      });
  }, [project.id, userId]);

  const selectedOption =
    designOptions.find((option) => option.id === selectedOptionId) ?? null;

  const handlePromptSaved = (session: PromptSession, message: string) => {
    setHistoryMessage(session.template_id ? `Template prompt saved locally. ${message}` : message);
  };

  const handleImagePromptAccepted = (prompt: string) => {
    setCurrentPrompt(prompt);
    setActiveCopilotMode("generate");
  };

  const handleClarificationsGenerated = (questions: ClarificationQuestion[]) => {
    setClarificationQuestions(questions);
    setShowOptionGenerator(false);
    setWorkspaceError(null);
    setHistoryMessage("Prompt saved locally. AI clarification questions generated.");
  };

  const handleSubmitAnswers = async (answers: ClarificationAnswer[]) => {
    setIsSubmittingAnswers(true);
    setWorkspaceError(null);
    try {
      await submitClarificationAnswers(project.id, userId, answers);
      setShowOptionGenerator(true);
      setHistoryMessage("Clarification answers saved. Ready to generate design options.");
    } catch (error) {
      setWorkspaceError(error instanceof Error ? error.message : "Unable to save answers.");
    } finally {
      setIsSubmittingAnswers(false);
    }
  };

  const handleGenerateOptions = async (count: number) => {
    setIsGeneratingOptions(true);
    setWorkspaceError(null);
    try {
      const response = await generateDesignOptions(project.id, userId, count);
      setDesignOptions(response.options);
      setSelectedOptionId(null);
      setHistoryMessage("AI design options generated.");
    } catch (error) {
      setWorkspaceError(error instanceof Error ? error.message : "Unable to generate options.");
    } finally {
      setIsGeneratingOptions(false);
    }
  };

  const handleSelectOption = async (optionId: string) => {
    setWorkspaceError(null);
    try {
      const response = await selectDesignOption(project.id, userId, optionId);
      setSelectedOptionId(response.selected_option.id);
      setHistoryMessage("Design option selected. Ready for CAD plan generation.");
    } catch (error) {
      setWorkspaceError(error instanceof Error ? error.message : "Unable to select option.");
    }
  };

  const refreshExportStatus = async () => {
    const response = await getExportStatus(project.id, userId);
    setExportStatus(response);
  };

  const handleExportsUpdated = (outputs: ExportStatusResponse["exports"]) => {
    setExportStatus({ project_id: project.id, exports: outputs });
    setParameterRefreshKey((key) => key + 1);
    void refreshExportStatus();
  };

  const handleRevisionCreated = () => {
    setRevisionRefreshKey((key) => key + 1);
    setParameterRefreshKey((key) => key + 1);
  };

  return (
    <AppShell variant="workspace">
      <WorkspaceTopBar
        freeCadAvailable={Boolean(freeCadStatus?.available)}
        onBackToDashboard={onBackToDashboard}
        project={project}
      />
      <section className="workspace-layout">
        <div className="workspace-main">
          <PreviewPanel selectedOption={selectedOption} />
          <div className="workspace-bottom-grid">
            <ParameterPanel
              allowedOperations={allowedOperations}
              exportStatus={exportStatus}
            />
            <DesignOptionsPanel
              isGenerating={isGeneratingOptions}
              onGenerate={handleGenerateOptions}
              onSelect={handleSelectOption}
              options={designOptions}
              selectedOptionId={selectedOptionId}
              showGenerator={showOptionGenerator}
              templateName={template?.name}
            />
            <ProjectHistoryPanel message={historyMessage} project={project} />
          </div>
          {workspaceError ? <div className="error-message">{workspaceError}</div> : null}
          {selectedOption ? (
            <CadGenerationPanel
              exportStatus={exportStatus}
              hasSelectedOption={Boolean(selectedOption)}
              onGenerated={handleExportsUpdated}
              onHistory={setHistoryMessage}
              projectId={project.id}
              userId={userId}
            />
          ) : null}
          <EditableParameterPanel
            onExportsUpdated={handleExportsUpdated}
            onHistory={setHistoryMessage}
            onRevisionCreated={handleRevisionCreated}
            projectId={project.id}
            refreshKey={parameterRefreshKey}
            userId={userId}
          />
          <RevisionHistoryPanel
            onExportsUpdated={handleExportsUpdated}
            onHistory={setHistoryMessage}
            projectId={project.id}
            refreshKey={revisionRefreshKey}
            userId={userId}
          />
          <ProjectHealthPanel
            onHistory={setHistoryMessage}
            projectId={project.id}
            userId={userId}
          />
          <LogsViewerPanel projectId={project.id} userId={userId} />
          <ProjectBackupPanel
            onHistory={setHistoryMessage}
            projectId={project.id}
            userId={userId}
          />
          <LearningMemoryPanel
            onHistory={setHistoryMessage}
            projectId={project.id}
            userId={userId}
          />
          {clarificationQuestions.length > 0 ? (
            <ClarificationForm
              isSubmitting={isSubmittingAnswers}
              onSubmit={handleSubmitAnswers}
              questions={clarificationQuestions}
            />
          ) : null}
        </div>
        <CopilotSidebar
          activeMode={activeCopilotMode}
          initialPrompt={currentPrompt}
          onClarificationsGenerated={handleClarificationsGenerated}
          onImagePromptAccepted={handleImagePromptAccepted}
          onModeChange={setActiveCopilotMode}
          onPromptSaved={handlePromptSaved}
          onHistory={setHistoryMessage}
          onExportsUpdated={handleExportsUpdated}
          onRevisionCreated={handleRevisionCreated}
          project={project}
          templateId={template?.id ?? null}
          userId={userId}
        />
      </section>
    </AppShell>
  );
}

export default WorkspacePage;
