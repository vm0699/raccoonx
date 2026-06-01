from fastapi import APIRouter, Query

from app.models.export import ExportStatusResponse
from app.services.exports.export_status import ExportStatusService

router = APIRouter(prefix="/projects/{project_id}/exports", tags=["exports"])
export_status = ExportStatusService()


@router.get("/status", response_model=ExportStatusResponse)
def get_export_status(project_id: str, user_id: str = Query(...)) -> ExportStatusResponse:
    return export_status.get_status(user_id=user_id, project_id=project_id)
