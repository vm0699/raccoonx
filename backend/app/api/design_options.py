from fastapi import APIRouter, Query

from app.models.design_option import DesignOptionsReadResponse
from app.services.ai.design_option_generator import DesignOptionGenerator
from app.services.llm.openai_provider import OpenAIProvider

router = APIRouter(prefix="/projects/{project_id}/design-options", tags=["design-options"])


def design_option_generator() -> DesignOptionGenerator:
    return DesignOptionGenerator(OpenAIProvider())


@router.get("", response_model=DesignOptionsReadResponse)
def get_design_options(
    project_id: str,
    user_id: str = Query(...),
) -> DesignOptionsReadResponse:
    return design_option_generator().read_options(user_id=user_id, project_id=project_id)
