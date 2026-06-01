from pydantic import BaseModel


class SketchUploadInfo(BaseModel):
    relative_path: str
    mime_type: str
    size_bytes: int
