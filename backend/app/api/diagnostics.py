from fastapi import APIRouter, Query

from app.models.diagnostics import AppDiagnosticsResponse
from app.services.diagnostics.environment_checker import EnvironmentChecker

router = APIRouter(prefix="/diagnostics", tags=["diagnostics"])


@router.get("/app", response_model=AppDiagnosticsResponse)
def app_diagnostics(user_id: str = Query("local-test-user")) -> AppDiagnosticsResponse:
    return EnvironmentChecker().check(user_id)
