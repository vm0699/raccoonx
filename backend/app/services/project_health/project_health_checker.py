from app.core.paths import user_projects_root
from app.models.project_health import ProjectHealthCheck, ProjectHealthResponse
from app.services.project_health.project_file_auditor import ProjectFileAuditor
from app.services.storage.local_project_metadata_store import LocalProjectMetadataStore


class ProjectHealthChecker:
    def __init__(self) -> None:
        self.project_store = LocalProjectMetadataStore()
        self.auditor = ProjectFileAuditor()

    def check(self, user_id: str, project_id: str) -> ProjectHealthResponse:
        project = self.project_store.get_project(user_id, project_id)
        root = user_projects_root(user_id) / project_id
        checks: list[ProjectHealthCheck] = []
        missing: list[str] = []
        stale: list[str] = []

        self._check_exists(checks, missing, root / "project.json", "project_json", "project.json exists.")
        for folder in self.auditor.required_folders:
            self._check_exists(checks, missing, root / folder, f"folder_{folder}", f"{folder}/ folder exists.")
        if project.current_phase in {"prompt_saved", "clarification_created", "clarification_answered", "design_options_generated", "design_option_selected"}:
            self._check_exists(checks, missing, root / "prompts" / "prompt_session.json", "prompt_session", "Prompt session exists.")
        if project.current_phase in {"clarification_created", "clarification_answered", "design_options_generated", "design_option_selected"}:
            self._check_exists(checks, missing, root / "prompts" / "clarification_qa.json", "clarification", "Clarification file exists.")
        if project.current_phase in {"design_option_selected", "cad_plan_generated", "cad_generated", "cad_regenerated"}:
            self._check_exists(checks, missing, root / "prompts" / "selected_option.json", "selected_option", "Selected option exists.")
        if project.cad.has_plan:
            self._check_exists(checks, missing, root / "cad" / "plan.json", "cad_plan", "CAD plan exists.")
        if project.cad.has_script:
            self._check_exists(checks, missing, root / "cad" / "script.py", "cad_script", "FreeCAD script exists.")
        if project.cad.has_step:
            self._check_exists(checks, missing, root / "cad" / "model.step", "step", "STEP export exists.")
        if project.cad.has_stl:
            self._check_exists(checks, missing, root / "cad" / "model.stl", "stl", "STL export exists.")
        if project.learning_memory_stale:
            stale.append("learning_memory")
            checks.append(ProjectHealthCheck(id="learning_memory", status="warning", message="Learning memory is stale."))
        for revision in (root / "revisions").glob("rev_*"):
            if revision.is_dir() and not (revision / "revision.json").exists():
                missing.append(f"revisions/{revision.name}/revision.json")
                checks.append(ProjectHealthCheck(id=f"revision_{revision.name}", status="warning", message=f"{revision.name} is missing revision.json."))
        status = "broken" if any(check.status == "broken" for check in checks) else "warning" if missing or stale else "healthy"
        actions = []
        if missing:
            actions.append("Run safe repair to recreate missing folders/placeholders where possible.")
        if stale:
            actions.append("Rebuild learning memory to capture latest project state.")
        return ProjectHealthResponse(
            project_id=project_id,
            status=status,
            checks=checks,
            missing_files=missing,
            stale_items=stale,
            repairable=True,
            recommended_actions=actions,
        )

    def _check_exists(self, checks: list[ProjectHealthCheck], missing: list[str], path, check_id: str, ok_message: str) -> None:
        if path.exists():
            checks.append(ProjectHealthCheck(id=check_id, status="ok", message=ok_message))
        else:
            rel = path.name if path.parent.name == path.parent.parent.name else str(path)
            missing.append(rel)
            checks.append(ProjectHealthCheck(id=check_id, status="broken", message=f"Missing {path.name}."))
