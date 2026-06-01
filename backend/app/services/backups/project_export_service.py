import shutil
from datetime import UTC, datetime

from app.core.paths import memory_vault_root, project_bundles_root, user_projects_root
from app.models.backup import ProjectExportBundleRequest, ProjectExportBundleResponse
from app.services.storage.local_project_metadata_store import LocalProjectMetadataStore, write_json


class ProjectExportService:
    def __init__(self) -> None:
        self.project_store = LocalProjectMetadataStore()

    def export(self, project_id: str, request: ProjectExportBundleRequest) -> ProjectExportBundleResponse:
        self.project_store.get_project(request.user_id, project_id)
        source = user_projects_root(request.user_id) / project_id
        timestamp = datetime.now(UTC).strftime("%Y%m%d%H%M%S")
        target = project_bundles_root() / f"{project_id}_{timestamp}"
        target.mkdir(parents=True, exist_ok=True)
        self._copy(source / "project.json", target / "project.json")
        for folder in ["prompts", "logs"]:
            self._copy_dir(source / folder, target / folder)
        if request.include_cad_files:
            self._copy_dir(source / "cad", target / "cad")
        if request.include_training_example:
            self._copy_dir(source / "memory", target / "memory")
        if request.include_obsidian_notes:
            notes = memory_vault_root() / "users" / request.user_id / "projects" / project_id
            self._copy_dir(notes, target / "obsidian-notes")
        (target / "README_PROJECT_EXPORT.md").write_text(f"# raccoonX Project Export\n\nProject: `{project_id}`\n", encoding="utf-8")
        write_json(target / "export_manifest.json", {"schema_version": "1.0", "project_id": project_id, "user_id": request.user_id, "created_at": datetime.now(UTC).isoformat()})
        return ProjectExportBundleResponse(status="success", bundle_path=str(target.relative_to(project_bundles_root().parents[1])))

    def _copy(self, source, target) -> None:
        if source.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target)

    def _copy_dir(self, source, target) -> None:
        if source.exists():
            shutil.copytree(source, target, dirs_exist_ok=True)
