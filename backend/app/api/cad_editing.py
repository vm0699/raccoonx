from fastapi import APIRouter, Query

from app.core.errors import ApiError
from app.core.logging import generation_log
from app.models.cad_edit import (
    CadEditAndRegenerateRequest,
    CadEditAndRegenerateResponse,
    CadEditApplyRequest,
    CadEditApplyResponse,
    CadEditInterpretRequest,
    CadEditInterpretResponse,
)
from app.models.cad_plan import CadPlan
from app.models.parameter import (
    EditableParametersResponse,
    ParameterUpdateRequest,
    ParameterUpdateResponse,
)
from app.services.ai.cad_edit_interpreter import CadEditInterpreter
from app.services.cad.cad_artifact_store import CadArtifactStore
from app.services.cad.cad_editing_service import CadEditingService
from app.services.cad.parameter_extractor import ParameterExtractor
from app.services.llm.openai_provider import OpenAIProvider
from app.services.storage.local_project_metadata_store import LocalProjectMetadataStore, read_json

router = APIRouter(prefix="/cad-editing/projects/{project_id}", tags=["cad-editing"])
project_store = LocalProjectMetadataStore()
artifacts = CadArtifactStore()
editing_service = CadEditingService()


def edit_interpreter() -> CadEditInterpreter:
    return CadEditInterpreter(OpenAIProvider())


@router.get("/parameters", response_model=EditableParametersResponse)
def get_parameters(project_id: str, user_id: str = Query(...)) -> EditableParametersResponse:
    project_store.get_project(user_id, project_id)
    plan_path = artifacts.plan_path(user_id, project_id)
    if not plan_path.exists():
        raise ApiError("CAD_PLAN_NOT_FOUND", "Generate a CAD model first to edit parameters.", 404)
    plan = CadPlan(**read_json(plan_path))
    generation_log(user_id, project_id, "Editable parameters loaded.")
    return EditableParametersResponse(
        project_id=project_id,
        parameters=ParameterExtractor().extract(plan.model_dump()),
    )


@router.patch("/parameters", response_model=ParameterUpdateResponse)
def update_parameters(project_id: str, request: ParameterUpdateRequest) -> ParameterUpdateResponse:
    return editing_service.update_parameters(
        user_id=request.user_id,
        project_id=project_id,
        updates=request.updates,
        regenerate=request.regenerate,
    )


@router.post("/interpret-edit", response_model=CadEditInterpretResponse)
def interpret_edit(project_id: str, request: CadEditInterpretRequest) -> CadEditInterpretResponse:
    response = edit_interpreter().interpret(request.user_id, project_id, request.edit_request)
    generation_log(request.user_id, project_id, "AI edit interpreted.")
    return response


@router.post("/apply-edit", response_model=CadEditApplyResponse)
def apply_edit(project_id: str, request: CadEditApplyRequest) -> CadEditApplyResponse:
    result = editing_service.apply_patch(
        user_id=request.user_id,
        project_id=project_id,
        edit_request=request.edit_request,
        patch=request.patch.model_dump(),
        regenerate=request.regenerate,
    )
    return CadEditApplyResponse(**result)


@router.post("/edit-and-regenerate", response_model=CadEditAndRegenerateResponse)
def edit_and_regenerate(project_id: str, request: CadEditAndRegenerateRequest) -> CadEditAndRegenerateResponse:
    interpreted = edit_interpreter().interpret(request.user_id, project_id, request.edit_request)
    if interpreted.clarification_needed or not request.auto_apply or not interpreted.patch:
        return CadEditAndRegenerateResponse(
            status="needs_confirmation",
            clarification_needed=interpreted.clarification_needed,
            questions=interpreted.questions,
            patch=interpreted.patch,
            summary=interpreted.summary,
        )
    result = editing_service.apply_patch(
        user_id=request.user_id,
        project_id=project_id,
        edit_request=request.edit_request,
        patch=interpreted.patch.model_dump(),
        regenerate=True,
    )
    return CadEditAndRegenerateResponse(
        status="success",
        summary=result["summary"],
        revision=result["revision"],
        outputs=result["outputs"],
    )
