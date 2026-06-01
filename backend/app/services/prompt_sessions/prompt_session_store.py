import uuid

from app.core.errors import ApiError
from app.core.logging import generation_log
from app.core.paths import user_projects_root
from app.models.prompt_session import (
    ClarificationCreateRequest,
    ClarificationStatus,
    ClarificationUpdateRequest,
    PromptSaveRequest,
    PromptSession,
)
from app.services.storage.local_project_metadata_store import (
    iso_now,
    read_json,
    write_json,
)
from app.services.storage.local_project_metadata_store import LocalProjectMetadataStore


class PromptSessionStore:
    def __init__(self) -> None:
        self.project_store = LocalProjectMetadataStore()

    def save_prompt(self, project_id: str, request: PromptSaveRequest) -> PromptSession:
        self.project_store.get_project(request.user_id, project_id)
        project_root = user_projects_root(request.user_id) / project_id
        prompt = request.prompt.strip()
        if not prompt:
            raise ApiError("EMPTY_PROMPT", "Prompt cannot be empty.", 400)

        now = iso_now()
        session_path = project_root / "prompts" / "prompt_session.json"
        existing_created_at = now
        existing_id = f"ps_{uuid.uuid4().hex[:12]}"
        if session_path.exists():
            existing = read_json(session_path)
            existing_created_at = existing.get("created_at", now)
            existing_id = existing.get("id", existing_id)

        session = PromptSession(
            id=existing_id,
            project_id=project_id,
            user_id=request.user_id,
            source=request.source,
            template_id=request.template_id,
            prompt=prompt,
            status="prompt_saved",
            next_step="clarification_questions",
            created_at=existing_created_at,
            updated_at=now,
        )
        (project_root / "prompts" / "original_prompt.md").write_text(prompt + "\n", encoding="utf-8")
        write_json(session_path, session.model_dump())
        self.project_store.update_project(
            request.user_id,
            project_id,
            {"current_phase": "prompt_saved", "updated_at": now},
        )
        generation_log(request.user_id, project_id, "Prompt saved locally.")
        return session

    def get_prompt_session(self, user_id: str, project_id: str) -> PromptSession:
        self.project_store.get_project(user_id, project_id)
        session_path = user_projects_root(user_id) / project_id / "prompts" / "prompt_session.json"
        if not session_path.exists():
            raise ApiError("PROMPT_SESSION_NOT_FOUND", "Prompt session not found.", 404)
        return PromptSession(**read_json(session_path))

    def save_clarification(
        self,
        project_id: str,
        request: ClarificationCreateRequest,
    ) -> ClarificationStatus:
        self.project_store.get_project(request.user_id, project_id)
        payload = {
            "project_id": project_id,
            "user_id": request.user_id,
            "status": "saved",
            "questions": [question.model_dump() for question in request.questions],
            "answers": [answer.model_dump() for answer in request.answers],
            "updated_at": iso_now(),
        }
        write_json(
            user_projects_root(request.user_id) / project_id / "prompts" / "clarification_qa.json",
            payload,
        )
        self.project_store.update_project(
            request.user_id,
            project_id,
            {"current_phase": "clarification_created", "updated_at": payload["updated_at"]},
        )
        generation_log(request.user_id, project_id, "Clarification session saved.")
        return ClarificationStatus(
            project_id=project_id,
            status="saved",
            question_count=len(request.questions),
            answer_count=len(request.answers),
        )

    def update_clarification(
        self,
        project_id: str,
        request: ClarificationUpdateRequest,
    ) -> ClarificationStatus:
        self.project_store.get_project(request.user_id, project_id)
        clarification_path = (
            user_projects_root(request.user_id) / project_id / "prompts" / "clarification_qa.json"
        )
        existing = read_json(clarification_path) if clarification_path.exists() else {}
        existing["answers"] = [answer.model_dump() for answer in request.answers]
        existing["status"] = "answered"
        existing["updated_at"] = iso_now()
        write_json(clarification_path, existing)
        self.project_store.update_project(
            request.user_id,
            project_id,
            {"current_phase": "clarification_answered", "updated_at": existing["updated_at"]},
        )
        generation_log(request.user_id, project_id, "Clarification answers updated.")
        return ClarificationStatus(
            project_id=project_id,
            status="answered",
            answer_count=len(request.answers),
        )
