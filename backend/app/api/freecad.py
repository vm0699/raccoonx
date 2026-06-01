from fastapi import APIRouter

from app.models.freecad import FreeCadPathUpdateRequest, FreeCadStatusResponse
from app.services.cad.freecad_detector import FreeCadDetector

router = APIRouter(prefix="/freecad", tags=["freecad"])
detector = FreeCadDetector()


@router.get("/status", response_model=FreeCadStatusResponse)
def freecad_status(user_id: str) -> FreeCadStatusResponse:
    return detector.status(user_id)


@router.patch("/settings/{user_id}", response_model=FreeCadStatusResponse)
def update_freecad_path(user_id: str, request: FreeCadPathUpdateRequest) -> FreeCadStatusResponse:
    return detector.update_path(user_id, request.freecad_path)
