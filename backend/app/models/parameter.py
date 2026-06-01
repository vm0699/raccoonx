from typing import Any, Literal

from pydantic import BaseModel


class EditableParameter(BaseModel):
    id: str
    label: str
    value: Any
    unit: str | None = None
    type: Literal["number", "boolean", "text"]
    min: float | None = None
    max: float | None = None
    source: str
    editable: bool = True


class EditableParametersResponse(BaseModel):
    project_id: str
    parameters: list[EditableParameter]


class ParameterUpdateRequest(BaseModel):
    user_id: str
    updates: dict[str, Any]
    regenerate: bool = True


class ParameterUpdateResponse(BaseModel):
    status: str
    project_id: str
    revision: dict[str, str]
    updated_parameters: dict[str, Any]
    regenerated: bool
    outputs: dict[str, Any] | None = None
