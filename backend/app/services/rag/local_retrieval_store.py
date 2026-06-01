from pathlib import Path

from app.core.paths import user_projects_root


class LocalRetrievalStore:
    def project_index_path(self, user_id: str, project_id: str) -> Path:
        return user_projects_root(user_id) / project_id / "memory" / "retrieval_index.json"
