from app.core.logging import generation_log
from app.models.dfm import DfmCheck, DfmCheckRequest, DfmCheckResponse
from app.services.storage.local_project_metadata_store import LocalProjectMetadataStore


class PrintingChecksPlaceholder:
    def __init__(self) -> None:
        self.project_store = LocalProjectMetadataStore()

    def check(self, request: DfmCheckRequest) -> DfmCheckResponse:
        if request.project_id:
            self.project_store.get_project(request.user_id, request.project_id)
            generation_log(request.user_id, request.project_id, "DFM placeholder requested.")
        message = "Real wall thickness checks will be implemented after CAD generation."
        if not request.plan:
            message = "No CAD plan available yet. Real DFM checks start after plan generation."
        return DfmCheckResponse(
            method="3d_printing",
            status="placeholder",
            score=None,
            checks=[
                DfmCheck(
                    name="Wall thickness",
                    status="not_evaluated",
                    message=message,
                )
            ],
        )
