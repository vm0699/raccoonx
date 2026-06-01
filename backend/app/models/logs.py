from pydantic import BaseModel


class ProjectLogResponse(BaseModel):
    project_id: str
    kind: str
    lines: list[str]
    line_count: int
    truncated: bool
    warning: str | None = None


class ProjectLogSummaryResponse(BaseModel):
    project_id: str
    generation_log_exists: bool
    error_log_exists: bool
    error_count_estimate: int
    last_generation_event: str | None = None
    last_error_event: str | None = None
