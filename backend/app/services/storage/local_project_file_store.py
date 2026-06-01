from pathlib import Path

from app.core.paths import user_projects_root
from app.services.storage.file_base import ProjectFileStore
from app.services.storage.local_project_metadata_store import write_json


class LocalProjectFileStore(ProjectFileStore):
    def create_project_files(self, user_id: str, project_id: str) -> Path:
        project_root = user_projects_root(user_id) / project_id
        for folder in ["prompts", "cad", "exports", "revisions", "memory", "logs", "uploads/sketches"]:
            (project_root / folder).mkdir(parents=True, exist_ok=True)

        self._write_text(project_root / "prompts" / "original_prompt.md", "")
        write_json(project_root / "prompts" / "clarification_qa.json", [])
        self._write_text(project_root / "prompts" / "image_to_prompt.md", "")
        self._write_text(project_root / "memory" / "design_notes.md", "")
        write_json(project_root / "memory" / "learned_preferences.json", {})
        self._write_text(project_root / "logs" / "generation.log", "")
        self._write_text(project_root / "logs" / "errors.log", "")
        return project_root

    def _write_text(self, path: Path, value: str) -> None:
        if not path.exists():
            path.write_text(value, encoding="utf-8")
