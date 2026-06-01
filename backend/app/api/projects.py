from fastapi import APIRouter, Query

from app.models.project import (
    ProjectCreateRequest,
    ProjectListResponse,
    ProjectMetadata,
    ProjectResponse,
)
from app.services.auth.local_auth import LocalAuthProvider
from app.services.storage.local_project_metadata_store import LocalProjectMetadataStore

router = APIRouter(prefix="/projects", tags=["projects"])
auth_provider = LocalAuthProvider()
project_store = LocalProjectMetadataStore()


@router.get("", response_model=ProjectListResponse)
def list_projects(user_id: str = Query(...)) -> ProjectListResponse:
    auth_provider.get_local_user()
    return ProjectListResponse(projects=project_store.list_projects(user_id))


@router.post("", response_model=ProjectResponse)
def create_project(request: ProjectCreateRequest) -> ProjectResponse:
    auth_provider.get_local_user()
    return ProjectResponse(project=project_store.create_project(request))


@router.get("/{project_id}", response_model=ProjectMetadata)
def get_project(project_id: str, user_id: str = Query(...)) -> ProjectMetadata:
    auth_provider.get_local_user()
    return project_store.get_project(user_id=user_id, project_id=project_id)
