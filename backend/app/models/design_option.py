from typing import Any

from pydantic import BaseModel, Field


class PreviewShape(BaseModel):
    kind: str
    role: str
    size: list[float]
    position: list[float]
    rotation: list[float]


class PreviewDescriptor(BaseModel):
    type: str
    shapes: list[PreviewShape]


class CadIntent(BaseModel):
    object_type: str
    manufacturing_method: str
    important_features: list[str]


class DesignOption(BaseModel):
    id: str
    name: str
    description: str
    style: str
    estimated_parameters: dict[str, Any]
    pros: list[str]
    cons: list[str]
    preview: PreviewDescriptor
    cad_intent: CadIntent


class DesignOptionsGenerateRequest(BaseModel):
    user_id: str
    option_count: int = Field(default=3, ge=1, le=4)


class DesignOptionsResponse(BaseModel):
    options: list[DesignOption]


class DesignOptionsReadResponse(BaseModel):
    options: list[DesignOption]
    selected_option: DesignOption | None = None


class DesignOptionSelectRequest(BaseModel):
    user_id: str
    option_id: str


class SelectedDesignOptionSummary(BaseModel):
    id: str
    name: str


class DesignOptionSelectResponse(BaseModel):
    selected_option: SelectedDesignOptionSummary
    next_step: str
