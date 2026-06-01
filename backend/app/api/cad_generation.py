from app.core.errors import ApiError
from app.core.logging import error_log, generation_log
from app.models.cad_generation import (
    CadGenerationRequest,
    CadPlanGenerationResponse,
    FreeCadRunRequest,
    FreeCadRunResponse,
    FreeCadScriptGenerationResponse,
)
from app.models.cad_plan import CadPlan, CadPlanValidationRequest
from app.services.ai.cad_plan_generator import CadPlanGenerator
from app.services.cad.cad_plan_validator import CadPlanValidator
from app.services.cad.freecad_runner import FreeCadRunner
from app.services.cad.freecad_script_generator import FreeCadScriptGenerator
from app.services.llm.openai_provider import OpenAIProvider
from app.services.storage.local_project_metadata_store import read_json
from app.services.cad.cad_artifact_store import CadArtifactStore
from fastapi import APIRouter

router = APIRouter(prefix="/cad-generation/projects/{project_id}", tags=["cad-generation"])


def plan_generator() -> CadPlanGenerator:
    return CadPlanGenerator(OpenAIProvider())


@router.post("/generate-plan", response_model=CadPlanGenerationResponse)
def generate_plan(project_id: str, request: CadGenerationRequest) -> CadPlanGenerationResponse:
    plan = plan_generator().generate(request.user_id, project_id)
    validation = CadPlanValidator().validate(
        CadPlanValidationRequest(
            project_id=project_id,
            user_id=request.user_id,
            plan=plan,
            save=True,
        )
    )
    if not validation.valid:
        error_log(
            request.user_id,
            project_id,
            f"CAD plan validation failed after generation: {[error.model_dump() for error in validation.errors]}",
        )
        raise ApiError(
            "CAD_PLAN_VALIDATION_FAILED",
            "CAD plan validation failed.",
            400,
            {"errors": [error.model_dump() for error in validation.errors]},
        )
    return CadPlanGenerationResponse(
        plan=plan,
        valid=True,
        errors=[],
        warnings=validation.warnings,
        next_step="freecad_script_generation",
    )


@router.post("/generate-script", response_model=FreeCadScriptGenerationResponse)
def generate_script(project_id: str, request: CadGenerationRequest) -> FreeCadScriptGenerationResponse:
    script_path = FreeCadScriptGenerator().generate(request.user_id, project_id)
    return FreeCadScriptGenerationResponse(
        script_path="cad/script.py",
        status="generated",
        next_step="freecad_execution",
    )


@router.post("/run-freecad", response_model=FreeCadRunResponse)
def run_freecad(project_id: str, request: FreeCadRunRequest) -> FreeCadRunResponse:
    outputs = FreeCadRunner().run(request.user_id, project_id, request.export_formats)
    return FreeCadRunResponse(
        status="success",
        outputs=outputs,
        message="CAD model generated successfully.",
    )


@router.post("/generate-and-run", response_model=FreeCadRunResponse)
def generate_and_run(project_id: str, request: FreeCadRunRequest) -> FreeCadRunResponse:
    artifacts = CadArtifactStore()
    if not artifacts.plan_path(request.user_id, project_id).exists():
        generation_log(request.user_id, project_id, "CAD plan missing; generating plan.")
        generate_plan(project_id, CadGenerationRequest(user_id=request.user_id))
    else:
        plan = CadPlan(**read_json(artifacts.plan_path(request.user_id, project_id)))
        validation = CadPlanValidator().validate_plan(request.user_id, project_id, plan, save=False)
        if not validation.valid:
            raise ApiError(
                "CAD_PLAN_VALIDATION_FAILED",
                "CAD plan validation failed.",
                400,
                {"errors": [error.model_dump() for error in validation.errors]},
            )
    generate_script(project_id, CadGenerationRequest(user_id=request.user_id))
    return run_freecad(project_id, request)
