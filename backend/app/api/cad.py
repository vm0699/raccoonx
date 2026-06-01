from fastapi import APIRouter

from app.models.cad_plan import (
    AllowedOperationsResponse,
    CadPlanValidationRequest,
    CadPlanValidationResponse,
)
from app.services.cad.allowed_operations import ALLOWED_OPERATIONS
from app.services.cad.cad_plan_validator import CadPlanValidator

router = APIRouter(prefix="/cad", tags=["cad"])
validator = CadPlanValidator()


@router.get("/allowed-operations", response_model=AllowedOperationsResponse)
def allowed_operations() -> AllowedOperationsResponse:
    return AllowedOperationsResponse(operations=ALLOWED_OPERATIONS)


@router.post("/validate-plan", response_model=CadPlanValidationResponse)
def validate_plan(request: CadPlanValidationRequest) -> CadPlanValidationResponse:
    return validator.validate(request)
