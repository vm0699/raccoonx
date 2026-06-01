from typing import Any

from pydantic import BaseModel, Field

from app.models.common import ValidationIssue


class CadPlan(BaseModel):
    project_name: str
    units: str
    object_type: str
    description: str = ""
    parameters: dict[str, Any]
    features: list[dict[str, Any]]
    exports: list[str] = Field(default_factory=lambda: ["STEP", "STL"])


class CadPlanValidationRequest(BaseModel):
    project_id: str | None = None
    user_id: str
    plan: CadPlan
    save: bool = True


class CadPlanValidationResponse(BaseModel):
    valid: bool
    errors: list[ValidationIssue]
    warnings: list[ValidationIssue]
    saved: bool


class AllowedOperationsResponse(BaseModel):
    operations: list[str]
