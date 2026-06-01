import json
import re
import uuid
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from app.core.errors import ApiError
from app.core.paths import user_projects_root
from app.models.project import (
    ProjectCadState,
    ProjectCreateRequest,
    ProjectFileRefs,
    ProjectMetadata,
    ProjectStorageInfo,
    ProjectSummary,
)
from app.services.storage.metadata_base import ProjectMetadataStore


def read_json(path: Path) -> dict[str, Any]:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise ApiError("FILE_NOT_FOUND", f"File not found: {path.name}", 404) from exc
    except json.JSONDecodeError as exc:
        raise ApiError("INVALID_JSON", f"Invalid JSON file: {path.name}", 500) from exc


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")


def iso_now() -> str:
    return datetime.now(UTC).isoformat()


def safe_project_id(name: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-") or "project"
    return f"px-{slug[:32]}-{uuid.uuid4().hex[:8]}"


class LocalProjectMetadataStore(ProjectMetadataStore):
    def list_projects(self, user_id: str) -> list[ProjectSummary]:
        projects_root = user_projects_root(user_id)
        projects_root.mkdir(parents=True, exist_ok=True)
        projects: list[ProjectSummary] = []
        for project_file in projects_root.glob("*/project.json"):
            data = read_json(project_file)
            projects.append(ProjectMetadata(**data))
        return sorted(projects, key=lambda project: project.updated_at, reverse=True)

    def create_project(self, request: ProjectCreateRequest) -> ProjectMetadata:
        from app.services.storage.local_project_file_store import LocalProjectFileStore

        project_id = safe_project_id(request.name)
        project_root = LocalProjectFileStore().create_project_files(request.user_id, project_id)
        now = iso_now()
        relative_root = f"users/{request.user_id}/projects/{project_id}"
        metadata = ProjectMetadata(
            id=project_id,
            user_id=request.user_id,
            name=request.name,
            source=request.source,
            status="draft",
            created_at=now,
            updated_at=now,
            path=relative_root,
            current_phase="created",
            storage=ProjectStorageInfo(
                mode="local",
                metadata_store="local_json",
                file_store="local_filesystem",
                relative_root=relative_root,
            ),
            file_refs=ProjectFileRefs(
                original_prompt="prompts/original_prompt.md",
                clarification_qa="prompts/clarification_qa.json",
                image_to_prompt="prompts/image_to_prompt.md",
                cad_plan="cad/plan.json",
                freecad_script="cad/script.py",
                fcstd="cad/model.FCStd",
                step="cad/model.step",
                stl="cad/model.stl",
                generation_log="logs/generation.log",
                error_log="logs/errors.log",
            ),
            cad=ProjectCadState(
                has_plan=False,
                has_script=False,
                has_step=False,
                has_stl=False,
            ),
        )
        write_json(project_root / "project.json", metadata.model_dump())
        return metadata

    def get_project(self, user_id: str, project_id: str) -> ProjectMetadata:
        project_file = user_projects_root(user_id) / project_id / "project.json"
        if not project_file.exists():
            raise ApiError(
                "PROJECT_NOT_FOUND",
                "Project not found for user.",
                404,
                {"project_id": project_id, "user_id": user_id},
            )
        data = read_json(project_file)
        return ProjectMetadata(**data)

    def update_project(
        self,
        user_id: str,
        project_id: str,
        updates: dict[str, Any],
    ) -> ProjectMetadata:
        project = self.get_project(user_id, project_id)
        data = project.model_dump()
        for key, value in updates.items():
            data[key] = value
        updated = ProjectMetadata(**data)
        write_json(user_projects_root(user_id) / project_id / "project.json", updated.model_dump())
        return updated
