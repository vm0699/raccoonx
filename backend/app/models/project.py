from pydantic import BaseModel


class ProjectStorageInfo(BaseModel):
    mode: str
    metadata_store: str
    file_store: str
    relative_root: str | None = None


class ProjectFileRefs(BaseModel):
    original_prompt: str
    clarification_qa: str
    image_to_prompt: str
    cad_plan: str
    freecad_script: str
    fcstd: str
    step: str
    stl: str
    generation_log: str
    error_log: str


class ProjectCadState(BaseModel):
    has_plan: bool
    has_script: bool
    has_step: bool
    has_stl: bool


class ProjectSummary(BaseModel):
    id: str
    name: str
    status: str
    created_at: str
    updated_at: str
    path: str
    storage: ProjectStorageInfo


class ProjectMetadata(ProjectSummary):
    user_id: str
    source: str
    current_phase: str
    file_refs: ProjectFileRefs
    cad: ProjectCadState
    revision_count: int = 0
    learning_memory_stale: bool = False


class ProjectListResponse(BaseModel):
    projects: list[ProjectSummary]


class ProjectCreateRequest(BaseModel):
    user_id: str
    name: str = "Untitled CAD Project"
    source: str = "new_project"


class ProjectResponse(BaseModel):
    project: ProjectMetadata
