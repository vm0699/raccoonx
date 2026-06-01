import shutil
from datetime import UTC, datetime

from app.core.paths import project_backups_root, user_projects_root
from app.models.backup import ProjectBackupRequest, ProjectBackupResponse
from app.services.storage.local_project_metadata_store import LocalProjectMetadataStore, write_json


class ProjectBackupService:
    def __init__(self) -> None:
        self.project_store = LocalProjectMetadataStore()

    def create(self, project_id: str, request: ProjectBackupRequest) -> ProjectBackupResponse:
        self.project_store.get_project(request.user_id, project_id)
        source = user_projects_root(request.user_id) / project_id
        timestamp = datetime.now(UTC).strftime("%Y%m%d%H%M%S")
        target = project_backups_root() / project_id / f"backup_{timestamp}"
        target.mkdir(parents=True, exist_ok=True)
        self._copy(source / "project.json", target / "project.json")
        self._copy_dir(source / "prompts", target / "prompts")
        if request.include_cad_files:
            self._copy_dir(source / "cad", target / "cad")
        if request.include_learning_memory:
            self._copy_dir(source / "memory", target / "memory")
        if request.include_logs:
            self._copy_dir(source / "logs", target / "logs")
        manifest = {
            "schema_version": "1.0",
            "project_id": project_id,
            "user_id": request.user_id,
            "created_at": datetime.now(UTC).isoformat(),
            "include_cad_files": request.include_cad_files,
            "include_learning_memory": request.include_learning_memory,
            "include_logs": request.include_logs,
        }
        write_json(target / "backup_manifest.json", manifest)
        return ProjectBackupResponse(status="success", backup_path=str(target.relative_to(project_backups_root().parents[1])), manifest_path=str((target / "backup_manifest.json").relative_to(project_backups_root().parents[1])))

    def _copy(self, source, target) -> None:
        if source.exists():
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source, target)

    def _copy_dir(self, source, target) -> None:
        if source.exists():
            shutil.copytree(source, target, dirs_exist_ok=True)
