from fastapi import APIRouter

from app.models.dfm import DfmCheckRequest, DfmCheckResponse
from app.services.dfm.printing_checks_placeholder import PrintingChecksPlaceholder

router = APIRouter(prefix="/dfm", tags=["dfm"])
checker = PrintingChecksPlaceholder()


@router.post("/3d-printing-check", response_model=DfmCheckResponse)
def printing_check(request: DfmCheckRequest) -> DfmCheckResponse:
    return checker.check(request)
