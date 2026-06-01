import { useEffect, useState } from "react";
import ActionCard from "../components/dashboard/ActionCard";
import StatusCard from "../components/dashboard/StatusCard";
import TemplateCard from "../components/dashboard/TemplateCard";
import AppShell from "../components/layout/AppShell";
import TopBar from "../components/layout/TopBar";
import Card from "../components/ui/Card";
import AppDiagnosticsPanel from "../components/settings/AppDiagnosticsPanel";
import { createProject, listProjects } from "../services/projectService";
import { listTemplates } from "../services/templateService";
import type { UserProfile } from "../types/auth";
import type { ProjectMetadata, ProjectSummary } from "../types/project";
import type { Template } from "../types/template";
import type { WorkspaceMode } from "../App";

type DashboardPageProps = {
  onOpenProject: (
    project: ProjectMetadata | ProjectSummary,
    starterPrompt?: string,
    template?: Template | null,
    mode?: WorkspaceMode,
  ) => void;
  user: UserProfile | null;
};

function DashboardPage({ onOpenProject, user }: DashboardPageProps) {
  const userId = user?.id ?? "local-test-user";
  const [projects, setProjects] = useState<ProjectSummary[]>([]);
  const [templates, setTemplates] = useState<Template[]>([]);
  const [isLoadingProjects, setIsLoadingProjects] = useState(true);
  const [isLoadingTemplates, setIsLoadingTemplates] = useState(true);
  const [isCreatingProject, setIsCreatingProject] = useState(false);
  const [creatingTemplateId, setCreatingTemplateId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    setIsLoadingProjects(true);
    setError(null);
    listProjects(userId)
      .then((response) => {
        if (active) {
          setProjects(response.projects);
        }
      })
      .catch((projectError) => {
        if (active) {
          setError(
            projectError instanceof Error
              ? projectError.message
              : "Unable to load local projects.",
          );
        }
      })
      .finally(() => {
        if (active) {
          setIsLoadingProjects(false);
        }
      });

    return () => {
      active = false;
    };
  }, [userId]);

  useEffect(() => {
    let active = true;
    setIsLoadingTemplates(true);
    listTemplates()
      .then((response) => {
        if (active) {
          setTemplates(response.templates);
        }
      })
      .catch((templateError) => {
        if (active) {
          setError(
            templateError instanceof Error
              ? templateError.message
              : "Unable to load templates.",
          );
        }
      })
      .finally(() => {
        if (active) {
          setIsLoadingTemplates(false);
        }
      });

    return () => {
      active = false;
    };
  }, []);

  const handleNewProject = async () => {
    setIsCreatingProject(true);
    setError(null);
    try {
      const response = await createProject({
        user_id: userId,
        name: "Untitled CAD Project",
        source: "new_project",
      });
      onOpenProject(response.project);
    } catch (projectError) {
      setError(
        projectError instanceof Error
          ? projectError.message
          : "Unable to create local project.",
      );
    } finally {
      setIsCreatingProject(false);
    }
  };

  const handleTemplateProject = async (template: Template) => {
    setCreatingTemplateId(template.id);
    setError(null);
    try {
      const response = await createProject({
        user_id: userId,
        name: template.name,
        source: "template",
      });
      onOpenProject(response.project, template.starter_prompt, template);
    } catch (projectError) {
      setError(
        projectError instanceof Error
          ? projectError.message
          : "Unable to create project from template.",
      );
    } finally {
      setCreatingTemplateId(null);
    }
  };

  const handleUploadSketch = async () => {
    setIsCreatingProject(true);
    setError(null);
    try {
      const response = await createProject({
        user_id: userId,
        name: "Sketch CAD Project",
        source: "sketch_upload",
      });
      onOpenProject(response.project, "", null, "sketch");
    } catch (projectError) {
      setError(
        projectError instanceof Error
          ? projectError.message
          : "Unable to create sketch project.",
      );
    } finally {
      setIsCreatingProject(false);
    }
  };

  return (
    <AppShell>
      <TopBar />
      <section className="dashboard-hero">
        <div>
          <span className="section-kicker">Local workspace</span>
          <h1>Create or open a CAD project</h1>
          <p>
            Start a prompt-driven model, prepare a sketch conversion, or open a
            future CAD workflow from the desktop shell.
          </p>
        </div>
      </section>

      <section className="action-grid" aria-label="Project actions">
        <ActionCard
          description={
            isCreatingProject
              ? "Creating local project folders..."
              : "Open a clean workspace for a new generated model."
          }
          icon="+"
          onClick={handleNewProject}
          disabled={isCreatingProject}
          statusLabel={isCreatingProject ? "Creating" : undefined}
          title="New Project"
        />
        <ActionCard
          description="Convert a rough sketch into an editable CAD prompt."
          icon="UP"
          onClick={handleUploadSketch}
          disabled={isCreatingProject}
          title="Upload Sketch"
        />
        <ActionCard
          description="Import an existing CAD file in a future phase."
          disabled
          icon="CAD"
          statusLabel="Coming soon"
          title="Open CAD"
        />
        <ActionCard
          description="Start from curated mechanical object templates later."
          disabled
          icon="TL"
          statusLabel="Coming soon"
          title="Templates"
        />
      </section>

      <section className="dashboard-panels">
        <Card className="recent-card">
          <span className="section-kicker">Recent Projects</span>
          {error ? <div className="error-message">{error}</div> : null}
          {isLoadingProjects ? (
            <div className="empty-state">Loading local projects...</div>
          ) : projects.length > 0 ? (
            <div className="recent-project-list">
              {projects.map((project) => (
                <button
                  className="recent-project-item"
                  key={project.id}
                  onClick={() => onOpenProject(project)}
                  type="button"
                >
                  <div>
                    <strong>{project.name}</strong>
                    <span>{project.status} - Local filesystem</span>
                  </div>
                  <span className="open-project-chip">Open</span>
                </button>
              ))}
            </div>
          ) : (
            <div className="empty-state">
              No recent projects yet. Create your first CAD model.
            </div>
          )}
        </Card>

        <StatusCard />
      </section>

      <AppDiagnosticsPanel userId={userId} />

      <section className="templates-section">
        <div className="section-heading">
          <span className="section-kicker">Template preview</span>
          <h2>Common CAD starters</h2>
        </div>
        <div className="template-grid">
          {isLoadingTemplates ? (
            <div className="empty-state">Loading templates...</div>
          ) : (
            templates.map((template) => (
              <TemplateCard
                disabled={creatingTemplateId !== null}
                key={template.id}
                onSelect={handleTemplateProject}
                template={template}
              />
            ))
          )}
        </div>
      </section>
    </AppShell>
  );
}

export default DashboardPage;
