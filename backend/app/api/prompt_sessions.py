from fastapi import APIRouter, Query

from app.models.prompt_session import (
    ClarificationCreateRequest,
    ClarificationResponse,
    ClarificationUpdateRequest,
    PromptSaveRequest,
    PromptSessionResponse,
)
from app.services.prompt_sessions.prompt_session_store import PromptSessionStore

router = APIRouter(prefix="/projects/{project_id}", tags=["prompt-sessions"])
prompt_store = PromptSessionStore()


@router.post("/prompt", response_model=PromptSessionResponse)
def save_prompt(project_id: str, request: PromptSaveRequest) -> PromptSessionResponse:
    return PromptSessionResponse(session=prompt_store.save_prompt(project_id, request))


@router.get("/prompt-session", response_model=PromptSessionResponse)
def get_prompt_session(
    project_id: str,
    user_id: str = Query(...),
) -> PromptSessionResponse:
    return PromptSessionResponse(session=prompt_store.get_prompt_session(user_id, project_id))


@router.post("/clarification-session", response_model=ClarificationResponse)
def save_clarification(
    project_id: str,
    request: ClarificationCreateRequest,
) -> ClarificationResponse:
    return ClarificationResponse(
        clarification=prompt_store.save_clarification(project_id, request)
    )


@router.patch("/clarification-session", response_model=ClarificationResponse)
def update_clarification(
    project_id: str,
    request: ClarificationUpdateRequest,
) -> ClarificationResponse:
    return ClarificationResponse(
        clarification=prompt_store.update_clarification(project_id, request)
    )
