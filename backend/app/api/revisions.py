import shutil

from fastapi import APIRouter, Query

from app.core.errors import ApiError
from app.core.logging import error_log, generation_log
from app.models.revision import (
    RevisionDetailResponse,
    RevisionListResponse,
    RevisionRestoreRequest,
    RevisionRestoreResponse,
)
from app.services.exports.export_status import ExportStatusService
from app.services.revisions.revision_snapshot import RevisionSnapshot
from app.services.revisions.revision_store import RevisionStore
from app.services.storage.local_project_metadata_store import LocalProjectMetadataStore, iso_now

router = APIRouter(prefix="/revisions/projects/{project_id}", tags=["revisions"])
revision_store = RevisionStore()
project_store = LocalProjectMetadataStore()
export_status = ExportStatusService()


@router.get("", response_model=RevisionListResponse)
def list_revisions(project_id: str, user_id: str = Query(...)) -> RevisionListResponse:
    project_store.get_project(user_id, project_id)
    return RevisionListResponse(
        project_id=project_id,
        revisions=revision_store.list(user_id, project_id),
    )


@router.get("/{revision_id}", response_model=RevisionDetailResponse)
def get_revision(project_id: str, revision_id: str, user_id: str = Query(...)) -> RevisionDetailResponse:
    project_store.get_project(user_id, project_id)
    return RevisionDetailResponse(
        project_id=project_id,
        revision=revision_store.get(user_id, project_id, revision_id),
    )


@router.post("/{revision_id}/restore", response_model=RevisionRestoreResponse)
def restore_revision(
    project_id: str,
    revision_id: str,
    request: RevisionRestoreRequest,
) -> RevisionRestoreResponse:
    project_store.get_project(request.user_id, project_id)
    revision_root = revision_store.revision_root(request.user_id, project_id, revision_id)
    if not revision_root.exists():
        raise ApiError("REVISION_NOT_FOUND", "Revision was not found.", 404)
    try:
        snapshot = RevisionSnapshot().create(request.user_id, project_id, "revision_restore_snapshot")
        active_cad = revision_store.project_root(request.user_id, project_id) / "cad"
        active_cad.mkdir(parents=True, exist_ok=True)
        for item in (revision_root / "cad").iterdir():
            if item.is_file():
                shutil.copy2(item, active_cad / item.name)
        outputs = export_status.get_status(request.user_id, project_id).exports
        project = project_store.get_project(request.user_id, project_id)
        cad = project.cad.model_dump()
        cad["has_plan"] = (active_cad / "plan.json").exists()
        cad["has_script"] = (active_cad / "script.py").exists()
        cad["has_step"] = outputs.step.available
        cad["has_stl"] = outputs.stl.available
        revision_count = len(list((revision_store.project_root(request.user_id, project_id) / "revisions").glob("rev_*")))
        project_store.update_project(
            request.user_id,
            project_id,
            {
                "current_phase": "revision_restored",
                "updated_at": iso_now(),
                "revision_count": revision_count,
                "learning_memory_stale": True,
                "cad": cad,
            },
        )
        generation_log(request.user_id, project_id, f"Revision restored: {revision_id}.")
        return RevisionRestoreResponse(
            status="success",
            project_id=project_id,
            restored_revision_id=revision_id,
            snapshot_revision_id=snapshot["id"],
            outputs=outputs.model_dump(),
        )
    except ApiError:
        raise
    except Exception as exc:
        error_log(request.user_id, project_id, f"Revision restore failed: {exc}")
        raise ApiError("REVISION_RESTORE_FAILED", "Unable to restore revision.", 500) from exc
