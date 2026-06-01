import json
from pathlib import Path
from typing import Any

from app.core.errors import ApiError
from app.core.paths import user_projects_root
from app.models.revision import RevisionSummary
from app.services.storage.local_project_metadata_store import read_json


class RevisionStore:
    def project_root(self, user_id: str, project_id: str) -> Path:
        return user_projects_root(user_id) / project_id

    def revisions_root(self, user_id: str, project_id: str) -> Path:
        root = self.project_root(user_id, project_id) / "revisions"
        root.mkdir(parents=True, exist_ok=True)
        return root

    def next_revision_id(self, user_id: str, project_id: str) -> str:
        revisions = [
            int(path.name.split("_", 1)[1])
            for path in self.revisions_root(user_id, project_id).glob("rev_*")
            if path.is_dir() and path.name.split("_", 1)[-1].isdigit()
        ]
        return f"rev_{(max(revisions) + 1 if revisions else 1):03d}"

    def revision_root(self, user_id: str, project_id: str, revision_id: str) -> Path:
        return self.revisions_root(user_id, project_id) / revision_id

    def list(self, user_id: str, project_id: str) -> list[RevisionSummary]:
        summaries: list[RevisionSummary] = []
        for revision_file in self.revisions_root(user_id, project_id).glob("rev_*/revision.json"):
            data = read_json(revision_file)
            revision_root = revision_file.parent
            summaries.append(
                RevisionSummary(
                    id=data.get("id", revision_root.name),
                    created_at=data.get("created_at", ""),
                    reason=data.get("reason", "unknown"),
                    path=f"revisions/{revision_root.name}",
                    has_step=(revision_root / "cad" / "model.step").exists(),
                    has_stl=(revision_root / "cad" / "model.stl").exists(),
                )
            )
        return sorted(summaries, key=lambda item: item.created_at, reverse=True)

    def get(self, user_id: str, project_id: str, revision_id: str) -> dict[str, Any]:
        revision_file = self.revision_root(user_id, project_id, revision_id) / "revision.json"
        if not revision_file.exists():
            raise ApiError("REVISION_NOT_FOUND", "Revision was not found.", 404)
        return json.loads(revision_file.read_text(encoding="utf-8"))
