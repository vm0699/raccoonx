from fastapi import APIRouter, Query

from app.core.paths import memory_vault_root
from app.models.memory import VaultStatusResponse

router = APIRouter(prefix="/memory", tags=["memory"])


@router.get("/vault/status", response_model=VaultStatusResponse)
def get_vault_status(user_id: str = Query(...)) -> VaultStatusResponse:
    root = memory_vault_root()
    user_projects = root / "users" / user_id / "projects"
    project_count = len(list(user_projects.iterdir())) if user_projects.exists() else 0
    return VaultStatusResponse(
        exists=root.exists(),
        path=str(root),
        user_id=user_id,
        project_count=project_count,
    )
