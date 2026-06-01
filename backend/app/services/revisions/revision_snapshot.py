import shutil
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from app.core.logging import generation_log
from app.services.revisions.revision_store import RevisionStore
from app.services.storage.local_project_metadata_store import write_json


class RevisionSnapshot:
    def __init__(self) -> None:
        self.store = RevisionStore()

    def create(
        self,
        user_id: str,
        project_id: str,
        reason: str,
        edit_request: str | None = None,
        edit_patch: dict[str, Any] | None = None,
    ) -> dict[str, str]:
        revision_id = self.store.next_revision_id(user_id, project_id)
        project_root = self.store.project_root(user_id, project_id)
        revision_root = self.store.revision_root(user_id, project_id, revision_id)
        for folder in ["cad", "prompts", "logs"]:
            (revision_root / folder).mkdir(parents=True, exist_ok=True)
        self._copy_existing(project_root / "cad", revision_root / "cad")
        self._copy_existing(project_root / "logs", revision_root / "logs")
        if edit_request is not None:
            (revision_root / "prompts" / "edit_request.md").write_text(edit_request, encoding="utf-8")
        if edit_patch is not None:
            write_json(revision_root / "prompts" / "edit_patch.json", edit_patch)
        now = datetime.now(UTC).isoformat()
        write_json(
            revision_root / "revision.json",
            {
                "id": revision_id,
                "project_id": project_id,
                "user_id": user_id,
                "created_at": now,
                "reason": reason,
                "path": f"revisions/{revision_id}",
                "cad": {
                    "plan": "cad/plan.json",
                    "script": "cad/script.py",
                    "fcstd": "cad/model.FCStd",
                    "step": "cad/model.step",
                    "stl": "cad/model.stl",
                },
                "prompts": {
                    "edit_request": "prompts/edit_request.md" if edit_request is not None else None,
                    "edit_patch": "prompts/edit_patch.json" if edit_patch is not None else None,
                },
            },
        )
        generation_log(user_id, project_id, f"Revision snapshot created: {revision_id} ({reason}).")
        return {"id": revision_id, "path": f"revisions/{revision_id}"}

    def _copy_existing(self, source_root: Path, target_root: Path) -> None:
        if not source_root.exists():
            return
        for item in source_root.iterdir():
            if item.is_file():
                shutil.copy2(item, target_root / item.name)
