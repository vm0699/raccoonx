from app.core.paths import user_projects_root
from app.models.logs import ProjectLogSummaryResponse
from app.services.storage.local_project_metadata_store import LocalProjectMetadataStore


class LogSummarizer:
    def __init__(self) -> None:
        self.project_store = LocalProjectMetadataStore()

    def summarize(self, user_id: str, project_id: str) -> ProjectLogSummaryResponse:
        self.project_store.get_project(user_id, project_id)
        log_root = user_projects_root(user_id) / project_id / "logs"
        generation = log_root / "generation.log"
        errors = log_root / "errors.log"
        generation_lines = self._lines(generation)
        error_lines = self._lines(errors)
        return ProjectLogSummaryResponse(
            project_id=project_id,
            generation_log_exists=generation.exists(),
            error_log_exists=errors.exists(),
            error_count_estimate=len([line for line in error_lines if line.strip()]),
            last_generation_event=generation_lines[-1] if generation_lines else None,
            last_error_event=error_lines[-1] if error_lines else None,
        )

    def _lines(self, path):
        if not path.exists():
            return []
        return [line for line in path.read_text(encoding="utf-8", errors="replace").splitlines() if line.strip()]
