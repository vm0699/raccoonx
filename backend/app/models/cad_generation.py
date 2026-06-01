from pydantic import BaseModel

from app.models.cad_plan import CadPlan
from app.models.common import ValidationIssue
from app.models.export import ExportStatus


class CadGenerationRequest(BaseModel):
    user_id: str


class CadPlanGenerationResponse(BaseModel):
    plan: CadPlan
    valid: bool
    errors: list[ValidationIssue]
    warnings: list[ValidationIssue]
    next_step: str


class FreeCadScriptGenerationResponse(BaseModel):
    script_path: str
    status: str
    next_step: str


class FreeCadRunRequest(BaseModel):
    user_id: str
    export_formats: list[str] = ["STEP", "STL"]


class FreeCadRunResponse(BaseModel):
    status: str
    outputs: ExportStatus
    message: str
