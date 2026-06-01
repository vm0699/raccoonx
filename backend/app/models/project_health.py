from typing import Literal

from pydantic import BaseModel

HealthStatus = Literal["ok", "warning", "broken", "healthy"]


class ProjectHealthCheck(BaseModel):
    id: str
    status: HealthStatus
    message: str


class ProjectHealthResponse(BaseModel):
    project_id: str
    status: Literal["healthy", "warning", "broken"]
    checks: list[ProjectHealthCheck]
    missing_files: list[str]
    stale_items: list[str]
    repairable: bool
    recommended_actions: list[str]


class ProjectRepairRequest(BaseModel):
    user_id: str
    repair_missing_folders: bool = True
    repair_missing_placeholder_files: bool = True
    do_not_overwrite_existing: bool = True


class ProjectRepairResponse(BaseModel):
    status: str
    actions: list[str]
    warnings: list[str]
