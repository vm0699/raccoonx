import { useState } from "react";
import DashboardPage from "./pages/DashboardPage";
import LoginPage from "./pages/LoginPage";
import WorkspacePage from "./pages/WorkspacePage";
import type { UserProfile } from "./types/auth";
import type { ProjectMetadata, ProjectSummary } from "./types/project";
import type { Template } from "./types/template";

type AppView = "login" | "dashboard" | "workspace";
export type WorkspaceMode = "generate" | "sketch" | "edit";

function App() {
  const [view, setView] = useState<AppView>("login");
  const [user, setUser] = useState<UserProfile | null>(null);
  const [selectedProject, setSelectedProject] = useState<ProjectMetadata | ProjectSummary | null>(
    null,
  );
  const [starterPrompt, setStarterPrompt] = useState("");
  const [selectedTemplate, setSelectedTemplate] = useState<Template | null>(null);
  const [workspaceMode, setWorkspaceMode] = useState<WorkspaceMode>("generate");

  const openWorkspace = (
    project: ProjectMetadata | ProjectSummary,
    prompt = "",
    template: Template | null = null,
    mode: WorkspaceMode = "generate",
  ) => {
    setSelectedProject(project);
    setStarterPrompt(prompt);
    setSelectedTemplate(template);
    setWorkspaceMode(mode);
    setView("workspace");
  };

  if (view === "dashboard") {
    return <DashboardPage onOpenProject={openWorkspace} user={user} />;
  }

  if (view === "workspace" && selectedProject) {
    return (
      <WorkspacePage
        onBackToDashboard={() => setView("dashboard")}
        project={selectedProject}
        starterPrompt={starterPrompt}
        template={selectedTemplate}
        initialMode={workspaceMode}
        userId={user?.id ?? "local-test-user"}
      />
    );
  }

  return (
    <LoginPage
      onContinue={(loggedInUser) => {
        setUser(loggedInUser);
        setView("dashboard");
      }}
    />
  );
}

export default App;
