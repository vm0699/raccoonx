from typing import Any

from pydantic import BaseModel


class DfmCheckRequest(BaseModel):
    project_id: str | None = None
    user_id: str
    plan: dict[str, Any] = {}


class DfmCheck(BaseModel):
    name: str
    status: str
    message: str


class DfmCheckResponse(BaseModel):
    method: str
    status: str
    score: int | None = None
    checks: list[DfmCheck]
