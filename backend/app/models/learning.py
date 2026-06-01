from typing import Any

from pydantic import BaseModel


class LearningBuildRequest(BaseModel):
    user_id: str
    include_obsidian: bool = True
    include_global_datasets: bool = True
    include_retrieval_index: bool = True


class LearningBuildOutputs(BaseModel):
    training_example: str | None = None
    training_example_markdown: str | None = None
    learning_summary: str | None = None
    user_feedback: str | None = None
    retrieval_index: str | None = None
    obsidian_project_folder: str | None = None
    datasets_updated: list[str] = []


class LearningBuildResponse(BaseModel):
    status: str
    project_id: str
    outputs: LearningBuildOutputs


class LearningStatusResponse(BaseModel):
    project_id: str
    has_training_example: bool
    has_retrieval_index: bool
    has_obsidian_notes: bool
    global_datasets_updated: bool
    learning_memory_stale: bool = False
    last_built_at: str | None = None


class LearningBuildAllRequest(BaseModel):
    include_obsidian: bool = True
    include_global_datasets: bool = True
    include_retrieval_index: bool = True


class LearningBuildAllResponse(BaseModel):
    status: str
    user_id: str
    projects_processed: int
    projects_succeeded: int
    projects_failed: int
    failures: list[dict[str, Any]]


class LearningExportBundleRequest(BaseModel):
    user_id: str
    format: str = "local_folder"
    include_obsidian: bool = True
    include_jsonl: bool = True
    include_project_memory: bool = True


class LearningExportBundleResponse(BaseModel):
    status: str
    bundle_path: str


class TrainingManifestResponse(BaseModel):
    manifest: dict[str, Any]
