from collections import deque

from app.core.paths import user_projects_root
from app.models.logs import ProjectLogResponse
from app.services.storage.local_project_metadata_store import LocalProjectMetadataStore


class LogReader:
    def __init__(self) -> None:
        self.project_store = LocalProjectMetadataStore()

    def read(self, user_id: str, project_id: str, kind: str, tail: int) -> ProjectLogResponse:
        self.project_store.get_project(user_id, project_id)
        filename = "errors.log" if kind == "errors" else "generation.log"
        path = user_projects_root(user_id) / project_id / "logs" / filename
        if not path.exists():
            return ProjectLogResponse(project_id=project_id, kind=kind, lines=[], line_count=0, truncated=False, warning=f"{filename} is missing.")
        lines = deque(maxlen=max(1, min(tail, 1000)))
        count = 0
        with path.open("r", encoding="utf-8", errors="replace") as handle:
            for line in handle:
                count += 1
                lines.append(line.rstrip("\n"))
        return ProjectLogResponse(project_id=project_id, kind=kind, lines=list(lines), line_count=count, truncated=count > len(lines))
