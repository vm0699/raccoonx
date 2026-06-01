from app.core.errors import ApiError
from app.core.logging import generation_log
from app.core.paths import user_projects_root
from app.models.clarification import (
    ClarificationAnswer,
    ClarificationAnswersResult,
    ClarificationQuestion,
)
from app.services.ai.prompts import CLARIFICATION_SYSTEM_PROMPT
from app.services.llm.base import LLMProvider
from app.services.prompt_sessions.prompt_session_store import PromptSessionStore
from app.services.storage.local_project_metadata_store import (
    LocalProjectMetadataStore,
    iso_now,
    read_json,
    write_json,
)


class ClarificationGenerator:
    def __init__(self, llm_provider: LLMProvider) -> None:
        self.llm_provider = llm_provider
        self.project_store = LocalProjectMetadataStore()
        self.prompt_store = PromptSessionStore()

    def generate(self, user_id: str, project_id: str) -> list[ClarificationQuestion]:
        self.project_store.get_project(user_id, project_id)
        session = self.prompt_store.get_prompt_session(user_id, project_id)
        schema_hint = {
            "questions": [
                {
                    "id": "q1",
                    "question": "What approximate dimensions should the object have?",
                    "type": "text",
                    "required": True,
                    "helper_text": "Example: 75mm wide, 120mm tall, 90mm deep.",
                    "options": [],
                }
            ]
        }
        user_prompt = f"""
Project prompt:
{session.prompt}

Source: {session.source}
Template id: {session.template_id}

Generate practical CAD clarification questions for this object.
"""
        result = self.llm_provider.generate_json(
            CLARIFICATION_SYSTEM_PROMPT,
            user_prompt,
            schema_hint,
        )
        raw_questions = result.get("questions")
        if not isinstance(raw_questions, list) or not raw_questions:
            raise ApiError("AI_INVALID_CLARIFICATIONS", "AI did not return clarification questions.", 502)

        questions = [
            ClarificationQuestion(
                id=str(item.get("id") or f"q{index + 1}"),
                question=str(item.get("question") or "").strip(),
                type=str(item.get("type") or "text"),
                required=bool(item.get("required", True)),
                helper_text=str(item.get("helper_text") or ""),
                options=[str(option) for option in item.get("options", [])],
            )
            for index, item in enumerate(raw_questions)
            if isinstance(item, dict)
        ]
        questions = [question for question in questions if question.question]
        if not questions:
            raise ApiError("AI_INVALID_CLARIFICATIONS", "AI returned empty clarification questions.", 502)

        if len(questions) > 7:
            questions = questions[:7]

        payload = {
            "project_id": project_id,
            "user_id": user_id,
            "status": "clarification_created",
            "questions": [question.model_dump() for question in questions],
            "answers": [],
            "updated_at": iso_now(),
        }
        write_json(
            user_projects_root(user_id) / project_id / "prompts" / "clarification_qa.json",
            payload,
        )
        self.project_store.update_project(
            user_id,
            project_id,
            {"current_phase": "clarification_created", "updated_at": payload["updated_at"]},
        )
        generation_log(user_id, project_id, "AI clarification questions generated.")
        return questions

    def save_answers(
        self,
        user_id: str,
        project_id: str,
        answers: list[ClarificationAnswer],
    ) -> ClarificationAnswersResult:
        self.project_store.get_project(user_id, project_id)
        clarification_path = (
            user_projects_root(user_id) / project_id / "prompts" / "clarification_qa.json"
        )
        if not clarification_path.exists():
            raise ApiError("CLARIFICATION_SESSION_NOT_FOUND", "Clarification session not found.", 404)

        data = read_json(clarification_path)
        questions = data.get("questions", [])
        answer_map = {answer.question_id: answer.answer.strip() for answer in answers}
        missing_required = [
            question.get("id")
            for question in questions
            if question.get("required", True) and not answer_map.get(str(question.get("id")))
        ]
        if missing_required:
            raise ApiError(
                "REQUIRED_CLARIFICATION_ANSWERS_MISSING",
                "Required clarification answers are missing.",
                400,
                {"question_ids": missing_required},
            )

        data["answers"] = [answer.model_dump() for answer in answers]
        data["status"] = "clarification_answered"
        data["updated_at"] = iso_now()
        write_json(clarification_path, data)
        self.project_store.update_project(
            user_id,
            project_id,
            {"current_phase": "clarification_answered", "updated_at": data["updated_at"]},
        )
        generation_log(user_id, project_id, "Clarification answers saved.")
        return ClarificationAnswersResult(
            project_id=project_id,
            status="clarification_answered",
            answer_count=len(answers),
        )
