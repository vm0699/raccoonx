from fastapi import APIRouter, Query

from app.models.logs import ProjectLogResponse, ProjectLogSummaryResponse
from app.services.logs.log_reader import LogReader
from app.services.logs.log_summarizer import LogSummarizer

router = APIRouter(prefix="/logs/projects/{project_id}", tags=["logs"])


@router.get("", response_model=ProjectLogResponse)
def get_project_log(
    project_id: str,
    user_id: str = Query(...),
    kind: str = Query("generation"),
    tail: int = Query(200),
) -> ProjectLogResponse:
    return LogReader().read(user_id, project_id, kind, tail)


@router.get("/summary", response_model=ProjectLogSummaryResponse)
def get_project_log_summary(project_id: str, user_id: str = Query(...)) -> ProjectLogSummaryResponse:
    return LogSummarizer().summarize(user_id, project_id)
