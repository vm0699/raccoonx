from typing import Any, Literal

from pydantic import BaseModel

CheckStatus = Literal["ok", "warning", "error"]


class DiagnosticCheck(BaseModel):
    status: CheckStatus
    message: str
    details: dict[str, Any] = {}


class AppDiagnosticsResponse(BaseModel):
    status: CheckStatus
    checks: dict[str, DiagnosticCheck]
    recommended_actions: list[str]
