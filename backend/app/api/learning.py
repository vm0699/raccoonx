from fastapi import APIRouter, Query

from app.models.learning import (
    LearningBuildAllRequest,
    LearningBuildAllResponse,
    LearningBuildRequest,
    LearningBuildResponse,
    LearningExportBundleRequest,
    LearningExportBundleResponse,
    LearningStatusResponse,
    TrainingManifestResponse,
)
from app.services.learning.dataset_manifest import DatasetManifest
from app.services.learning.export_bundle_builder import ExportBundleBuilder
from app.services.memory.project_memory_builder import ProjectMemoryBuilder
from app.services.storage.local_project_metadata_store import LocalProjectMetadataStore

router = APIRouter(prefix="/learning", tags=["learning"])
memory_builder = ProjectMemoryBuilder()
project_store = LocalProjectMetadataStore()
dataset_manifest = DatasetManifest()
export_bundle_builder = ExportBundleBuilder()


@router.post("/projects/{project_id}/build", response_model=LearningBuildResponse)
def build_project_memory(project_id: str, request: LearningBuildRequest) -> LearningBuildResponse:
    return memory_builder.build(
        user_id=request.user_id,
        project_id=project_id,
        include_obsidian=request.include_obsidian,
        include_global_datasets=request.include_global_datasets,
        include_retrieval_index=request.include_retrieval_index,
    )


@router.get("/projects/{project_id}/status", response_model=LearningStatusResponse)
def get_project_memory_status(project_id: str, user_id: str = Query(...)) -> LearningStatusResponse:
    return LearningStatusResponse(**memory_builder.status(user_id=user_id, project_id=project_id))


@router.post("/users/{user_id}/build-all", response_model=LearningBuildAllResponse)
def build_all_project_memory(user_id: str, request: LearningBuildAllRequest) -> LearningBuildAllResponse:
    projects = project_store.list_projects(user_id)
    failures: list[dict] = []
    succeeded = 0
    for project in projects:
        try:
            memory_builder.build(
                user_id=user_id,
                project_id=project.id,
                include_obsidian=request.include_obsidian,
                include_global_datasets=request.include_global_datasets,
                include_retrieval_index=request.include_retrieval_index,
            )
            succeeded += 1
        except Exception as exc:
            failures.append({"project_id": project.id, "error": str(exc)})
    return LearningBuildAllResponse(
        status="success" if not failures else "partial",
        user_id=user_id,
        projects_processed=len(projects),
        projects_succeeded=succeeded,
        projects_failed=len(failures),
        failures=failures,
    )


@router.get("/training/manifest", response_model=TrainingManifestResponse)
def get_training_manifest() -> TrainingManifestResponse:
    return TrainingManifestResponse(manifest=dataset_manifest.read())


@router.post("/export-bundle", response_model=LearningExportBundleResponse)
def export_learning_bundle(request: LearningExportBundleRequest) -> LearningExportBundleResponse:
    bundle_path = export_bundle_builder.build(
        user_id=request.user_id,
        include_obsidian=request.include_obsidian,
        include_jsonl=request.include_jsonl,
        include_project_memory=request.include_project_memory,
    )
    return LearningExportBundleResponse(status="success", bundle_path=bundle_path)
