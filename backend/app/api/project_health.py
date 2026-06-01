from fastapi import APIRouter, Query

from app.models.project_health import ProjectHealthResponse, ProjectRepairRequest, ProjectRepairResponse
from app.services.project_health.project_health_checker import ProjectHealthChecker
from app.services.project_health.project_recovery import ProjectRecovery

router = APIRouter(prefix="/project-health/projects/{project_id}", tags=["project-health"])


@router.get("", response_model=ProjectHealthResponse)
def get_project_health(project_id: str, user_id: str = Query(...)) -> ProjectHealthResponse:
    return ProjectHealthChecker().check(user_id, project_id)


@router.post("/repair", response_model=ProjectRepairResponse)
def repair_project(project_id: str, request: ProjectRepairRequest) -> ProjectRepairResponse:
    return ProjectRecovery().repair(project_id, request)
