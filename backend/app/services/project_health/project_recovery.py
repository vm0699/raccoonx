from datetime import UTC, datetime

from app.core.paths import user_projects_root
from app.models.project_health import ProjectRepairRequest, ProjectRepairResponse
from app.services.project_health.project_file_auditor import ProjectFileAuditor
from app.services.storage.local_project_metadata_store import LocalProjectMetadataStore, write_json


class ProjectRecovery:
    def __init__(self) -> None:
        self.project_store = LocalProjectMetadataStore()
        self.auditor = ProjectFileAuditor()

    def repair(self, project_id: str, request: ProjectRepairRequest) -> ProjectRepairResponse:
        self.project_store.get_project(request.user_id, project_id)
        root = user_projects_root(request.user_id) / project_id
        actions: list[str] = []
        warnings: list[str] = []
        if request.repair_missing_folders:
            for folder in self.auditor.required_folders:
                path = root / folder
                if not path.exists():
                    path.mkdir(parents=True, exist_ok=True)
                    actions.append(f"Created missing {folder}/")
        if request.repair_missing_placeholder_files:
            for rel in self.auditor.safe_placeholder_files:
                path = root / rel
                if path.exists() and request.do_not_overwrite_existing:
                    continue
                path.parent.mkdir(parents=True, exist_ok=True)
                if rel.endswith(".json"):
                    write_json(path, {})
                else:
                    path.write_text("", encoding="utf-8")
                actions.append(f"Created missing {rel}")
            feedback = root / "memory" / "user_feedback.json"
            if not feedback.exists():
                write_json(feedback, {"rating": None, "notes": "", "accepted_for_training": True, "updated_at": datetime.now(UTC).isoformat()})
                actions.append("Created missing memory/user_feedback.json")
        if not actions:
            warnings.append("No safe repair actions were needed.")
        return ProjectRepairResponse(status="repaired", actions=actions, warnings=warnings)
