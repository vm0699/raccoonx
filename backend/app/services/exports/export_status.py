from pathlib import Path

from app.core.logging import generation_log
from app.core.paths import user_projects_root
from app.models.export import ExportItemStatus, ExportStatus, ExportStatusResponse
from app.services.storage.local_project_metadata_store import LocalProjectMetadataStore


class ExportStatusService:
    def __init__(self) -> None:
        self.project_store = LocalProjectMetadataStore()

    def get_status(self, user_id: str, project_id: str) -> ExportStatusResponse:
        self.project_store.get_project(user_id, project_id)
        cad_root = user_projects_root(user_id) / project_id / "cad"
        generation_log(user_id, project_id, "Export status requested.")
        return ExportStatusResponse(
            project_id=project_id,
            exports=ExportStatus(
                fcstd=self._status(cad_root, "model.FCStd"),
                step=self._status(cad_root, "model.step"),
                stl=self._status(cad_root, "model.stl"),
            ),
        )

    def _status(self, cad_root: Path, filename: str) -> ExportItemStatus:
        path = cad_root / filename
        return ExportItemStatus(
            available=path.exists() and path.stat().st_size > 0,
            path=f"cad/{filename}" if path.exists() else None,
        )
