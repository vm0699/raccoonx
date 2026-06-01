from app.core.logging import generation_log
from app.models.export import ExportItemStatus, ExportStatus, ExportStatusResponse
from app.services.storage.local_project_metadata_store import LocalProjectMetadataStore


class ExportStatusPlaceholder:
    def __init__(self) -> None:
        self.project_store = LocalProjectMetadataStore()

    def get_status(self, user_id: str, project_id: str) -> ExportStatusResponse:
        self.project_store.get_project(user_id, project_id)
        generation_log(user_id, project_id, "Export status requested.")
        return ExportStatusResponse(
            project_id=project_id,
            exports=ExportStatus(
                fcstd=ExportItemStatus(available=False, path=None),
                step=ExportItemStatus(available=False, path=None),
                stl=ExportItemStatus(available=False, path=None),
            ),
        )
