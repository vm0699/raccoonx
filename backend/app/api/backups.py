from fastapi import APIRouter

from app.models.backup import (
    ProjectBackupRequest,
    ProjectBackupResponse,
    ProjectExportBundleRequest,
    ProjectExportBundleResponse,
)
from app.services.backups.project_backup_service import ProjectBackupService
from app.services.backups.project_export_service import ProjectExportService

router = APIRouter(prefix="/backups/projects/{project_id}", tags=["backups"])


@router.post("/create", response_model=ProjectBackupResponse)
def create_project_backup(project_id: str, request: ProjectBackupRequest) -> ProjectBackupResponse:
    return ProjectBackupService().create(project_id, request)


@router.post("/export-bundle", response_model=ProjectExportBundleResponse)
def create_project_export_bundle(project_id: str, request: ProjectExportBundleRequest) -> ProjectExportBundleResponse:
    return ProjectExportService().export(project_id, request)
