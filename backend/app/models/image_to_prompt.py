from pydantic import BaseModel, Field


class ImageToPromptSession(BaseModel):
    project_id: str
    user_id: str
    source_image_path: str
    generated_prompt: str
    detected_object_type: str = "unknown"
    confidence: str = "medium"
    observed_features: list[str] = Field(default_factory=list)
    missing_information: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    status: str
    next_step: str
    created_at: str


class ImageToPromptResponse(BaseModel):
    image_prompt: ImageToPromptSession


class UseImagePromptRequest(BaseModel):
    user_id: str
    edited_prompt: str
