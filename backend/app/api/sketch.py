from fastapi import APIRouter, File, Form, UploadFile

from app.core.errors import ApiError
from app.core.logging import error_log, generation_log
from app.core.paths import user_projects_root
from app.models.image_to_prompt import (
    ImageToPromptResponse,
    ImageToPromptSession,
    UseImagePromptRequest,
)
from app.models.prompt_session import PromptSaveRequest, PromptSessionResponse
from app.services.llm.openai_provider import OpenAIProvider
from app.services.prompt_sessions.prompt_session_store import PromptSessionStore
from app.services.sketch.image_store import ImageStore
from app.services.sketch.image_to_prompt_generator import ImageToPromptGenerator
from app.services.sketch.image_validator import ImageValidator
from app.services.storage.local_project_metadata_store import read_json
from app.services.storage.local_project_metadata_store import LocalProjectMetadataStore

router = APIRouter(prefix="/sketch/projects/{project_id}", tags=["sketch"])
project_store = LocalProjectMetadataStore()
prompt_store = PromptSessionStore()


@router.post("/image-to-prompt", response_model=ImageToPromptResponse)
async def image_to_prompt(
    project_id: str,
    user_id: str = Form(...),
    image: UploadFile = File(...),
) -> ImageToPromptResponse:
    project_store.get_project(user_id, project_id)
    generation_log(user_id, project_id, "Sketch upload started.")
    try:
        data = await image.read()
        suffix, mime_type = ImageValidator().validate(
            image.filename or "",
            image.content_type,
            data,
        )
        saved_image = ImageStore().save(user_id, project_id, suffix, mime_type, data)
        generation_log(user_id, project_id, f"Sketch saved: {saved_image.relative_path}")
        session = ImageToPromptGenerator(OpenAIProvider()).generate(
            user_id,
            project_id,
            saved_image,
        )
        return ImageToPromptResponse(image_prompt=session)
    except ApiError:
        raise
    except Exception as exc:
        error_log(user_id, project_id, f"Image upload failed: {exc}")
        raise ApiError("IMAGE_UPLOAD_FAILED", "Image upload failed.", 500) from exc


@router.get("/image-to-prompt", response_model=ImageToPromptResponse)
def get_image_to_prompt(project_id: str, user_id: str) -> ImageToPromptResponse:
    project_store.get_project(user_id, project_id)
    session_path = (
        user_projects_root(user_id) / project_id / "prompts" / "image_to_prompt_session.json"
    )
    if not session_path.exists():
        raise ApiError("IMAGE_TO_PROMPT_SESSION_NOT_FOUND", "Image-to-prompt session not found.", 404)
    return ImageToPromptResponse(image_prompt=ImageToPromptSession(**read_json(session_path)))


@router.post("/use-image-prompt", response_model=PromptSessionResponse)
def use_image_prompt(project_id: str, request: UseImagePromptRequest) -> PromptSessionResponse:
    project_store.get_project(request.user_id, project_id)
    prompt = request.edited_prompt.strip()
    if not prompt:
        raise ApiError("PROMPT_SAVE_FAILED", "Edited prompt cannot be empty.", 400)
    try:
        session = prompt_store.save_prompt(
            project_id,
            PromptSaveRequest(
                user_id=request.user_id,
                prompt=prompt,
                source="image",
                template_id=None,
            ),
        )
        generation_log(
            request.user_id,
            project_id,
            "Image-generated prompt accepted and saved as project prompt.",
        )
        return PromptSessionResponse(session=session)
    except ApiError:
        raise
    except Exception as exc:
        raise ApiError("PROMPT_SAVE_FAILED", "Image-generated prompt could not be saved.", 500) from exc
