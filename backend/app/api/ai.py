from fastapi import APIRouter

from app.core.config import settings
from app.models.ai import AiStatusResponse
from app.models.clarification import (
    ClarificationAnswersRequest,
    ClarificationAnswersResponse,
    ClarificationGenerateRequest,
    ClarificationGenerateResponse,
    ClarificationGenerateResult,
)
from app.models.design_option import (
    DesignOptionSelectRequest,
    DesignOptionSelectResponse,
    DesignOptionsGenerateRequest,
    DesignOptionsResponse,
)
from app.services.ai.clarification_generator import ClarificationGenerator
from app.services.ai.design_option_generator import DesignOptionGenerator
from app.services.llm.openai_provider import OpenAIProvider

router = APIRouter(prefix="/ai", tags=["ai"])


def clarification_generator() -> ClarificationGenerator:
    return ClarificationGenerator(OpenAIProvider())


def design_option_generator() -> DesignOptionGenerator:
    return DesignOptionGenerator(OpenAIProvider())


@router.get("/status", response_model=AiStatusResponse)
def ai_status() -> AiStatusResponse:
    return AiStatusResponse(
        provider="openai",
        model=settings.openai_model,
        configured=bool(settings.openai_api_key),
    )


@router.post(
    "/projects/{project_id}/generate-clarifications",
    response_model=ClarificationGenerateResponse,
)
def generate_clarifications(
    project_id: str,
    request: ClarificationGenerateRequest,
) -> ClarificationGenerateResponse:
    questions = clarification_generator().generate(request.user_id, project_id)
    return ClarificationGenerateResponse(
        clarification=ClarificationGenerateResult(
            project_id=project_id,
            status="clarification_created",
            questions=questions,
        )
    )


@router.patch(
    "/projects/{project_id}/clarifications/answers",
    response_model=ClarificationAnswersResponse,
)
def submit_clarification_answers(
    project_id: str,
    request: ClarificationAnswersRequest,
) -> ClarificationAnswersResponse:
    return ClarificationAnswersResponse(
        clarification=clarification_generator().save_answers(
            request.user_id,
            project_id,
            request.answers,
        )
    )


@router.post(
    "/projects/{project_id}/generate-design-options",
    response_model=DesignOptionsResponse,
)
def generate_design_options(
    project_id: str,
    request: DesignOptionsGenerateRequest,
) -> DesignOptionsResponse:
    return DesignOptionsResponse(
        options=design_option_generator().generate(
            request.user_id,
            project_id,
            request.option_count,
        )
    )


@router.post(
    "/projects/{project_id}/select-design-option",
    response_model=DesignOptionSelectResponse,
)
def select_design_option(
    project_id: str,
    request: DesignOptionSelectRequest,
) -> DesignOptionSelectResponse:
    selected = design_option_generator().select(
        request.user_id,
        project_id,
        request.option_id,
    )
    return DesignOptionSelectResponse(
        selected_option=selected,
        next_step="cad_plan_generation",
    )
