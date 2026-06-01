import base64

from app.core.errors import ApiError
from app.core.logging import error_log, generation_log
from app.core.paths import user_projects_root
from app.models.image_to_prompt import ImageToPromptSession
from app.models.sketch import SketchUploadInfo
from app.services.ai.prompts import IMAGE_TO_PROMPT_SYSTEM_PROMPT
from app.services.llm.base import LLMProvider
from app.services.storage.local_project_metadata_store import LocalProjectMetadataStore, iso_now, write_json


class ImageToPromptGenerator:
    def __init__(self, llm_provider: LLMProvider) -> None:
        self.llm_provider = llm_provider
        self.project_store = LocalProjectMetadataStore()

    def generate(
        self,
        user_id: str,
        project_id: str,
        image: SketchUploadInfo,
    ) -> ImageToPromptSession:
        self.project_store.get_project(user_id, project_id)
        image_path = user_projects_root(user_id) / project_id / image.relative_path
        if not image_path.exists():
            raise ApiError("IMAGE_UPLOAD_FAILED", "Uploaded image could not be read.", 500)

        schema_hint = {
            "detected_object_type": "phone_stand",
            "confidence": "medium",
            "generated_prompt": "Create a desktop phone stand with...",
            "observed_features": ["rectangular base"],
            "missing_information": ["overall dimensions"],
            "warnings": ["Image is a rough sketch, dimensions are estimated."],
        }
        generation_log(user_id, project_id, "Image-to-prompt generation started.")
        try:
            result = self.llm_provider.generate_vision_json(
                IMAGE_TO_PROMPT_SYSTEM_PROMPT,
                "Convert this sketch/reference image into an editable CAD-generation prompt for raccoonX.",
                base64.b64encode(image_path.read_bytes()).decode("ascii"),
                image.mime_type,
                schema_hint,
            )
        except Exception as exc:
            error_log(user_id, project_id, f"Image-to-prompt generation failed: {exc}")
            raise

        generated_prompt = str(result.get("generated_prompt") or "").strip()
        if not generated_prompt:
            raise ApiError("IMAGE_TO_PROMPT_FAILED", "OpenAI Vision did not return a generated prompt.", 502)

        now = iso_now()
        session = ImageToPromptSession(
            project_id=project_id,
            user_id=user_id,
            source_image_path=image.relative_path,
            generated_prompt=generated_prompt,
            detected_object_type=str(result.get("detected_object_type") or "unknown"),
            confidence=str(result.get("confidence") or "medium"),
            observed_features=[str(item) for item in result.get("observed_features", [])],
            missing_information=[str(item) for item in result.get("missing_information", [])],
            warnings=[str(item) for item in result.get("warnings", [])],
            status="image_prompt_generated",
            next_step="edit_prompt_or_start_clarification",
            created_at=now,
        )
        project_root = user_projects_root(user_id) / project_id
        (project_root / "prompts" / "image_to_prompt.md").write_text(generated_prompt + "\n", encoding="utf-8")
        write_json(project_root / "prompts" / "image_to_prompt_session.json", session.model_dump())
        self.project_store.update_project(
            user_id,
            project_id,
            {"current_phase": "image_prompt_generated", "updated_at": now},
        )
        generation_log(user_id, project_id, "Image-to-prompt generated.")
        return session
