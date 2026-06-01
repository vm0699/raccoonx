from pydantic import BaseModel, Field


class UserSettings(BaseModel):
    freecad_path: str = ""
    openai_api_key_configured: bool = False
    theme: str = "light"
    default_export_formats: list[str] = Field(default_factory=lambda: ["STEP", "STL"])
    storage_mode: str = "local"
    metadata_store: str = "local_json"
    file_store: str = "local_filesystem"


class SettingsUpdateRequest(BaseModel):
    freecad_path: str | None = None
    theme: str | None = None
    default_export_formats: list[str] | None = None
