from pydantic import BaseModel


class FreeCadStatusResponse(BaseModel):
    configured: bool
    available: bool
    path: str | None = None
    source: str | None = None
    message: str


class FreeCadPathUpdateRequest(BaseModel):
    freecad_path: str
