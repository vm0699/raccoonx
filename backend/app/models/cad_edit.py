from typing import Any

from pydantic import BaseModel


class CadEditInterpretRequest(BaseModel):
    user_id: str
    edit_request: str


class CadPlanPatch(BaseModel):
    type: str
    operations: list[dict[str, Any]]


class CadEditInterpretResponse(BaseModel):
    clarification_needed: bool = False
    questions: list[str] = []
    patch: CadPlanPatch | None = None
    summary: str
    warnings: list[str] = []
    requires_confirmation: bool = True


class CadEditApplyRequest(BaseModel):
    user_id: str
    edit_request: str
    patch: CadPlanPatch
    regenerate: bool = True


class CadEditApplyResponse(BaseModel):
    status: str
    summary: str
    revision: dict[str, str]
    outputs: dict[str, Any] | None = None


class CadEditAndRegenerateRequest(BaseModel):
    user_id: str
    edit_request: str
    auto_apply: bool = False


class CadEditAndRegenerateResponse(BaseModel):
    status: str
    clarification_needed: bool = False
    questions: list[str] = []
    patch: CadPlanPatch | None = None
    summary: str
    revision: dict[str, str] | None = None
    outputs: dict[str, Any] | None = None
