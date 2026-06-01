from pydantic import BaseModel


class ExportItemStatus(BaseModel):
    available: bool
    path: str | None = None


class ExportStatus(BaseModel):
    fcstd: ExportItemStatus
    step: ExportItemStatus
    stl: ExportItemStatus


class ExportStatusResponse(BaseModel):
    project_id: str
    exports: ExportStatus
