from typing import Any

from pydantic import BaseModel


class RevisionSummary(BaseModel):
    id: str
    created_at: str
    reason: str
    path: str
    has_step: bool
    has_stl: bool


class RevisionListResponse(BaseModel):
    project_id: str
    revisions: list[RevisionSummary]


class RevisionDetailResponse(BaseModel):
    project_id: str
    revision: dict[str, Any]


class RevisionRestoreRequest(BaseModel):
    user_id: str


class RevisionRestoreResponse(BaseModel):
    status: str
    project_id: str
    restored_revision_id: str
    snapshot_revision_id: str
    outputs: dict[str, Any]
