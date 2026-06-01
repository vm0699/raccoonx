import json

from app.core.errors import ApiError
from app.models.cad_edit import CadEditInterpretResponse, CadPlanPatch
from app.services.ai.prompts import CAD_EDIT_SYSTEM_PROMPT
from app.services.cad.cad_artifact_store import CadArtifactStore
from app.services.cad.cad_plan_patch_validator import CadPlanPatchValidator
from app.services.llm.base import LLMProvider
from app.services.storage.local_project_metadata_store import LocalProjectMetadataStore, read_json


class CadEditInterpreter:
    def __init__(self, provider: LLMProvider) -> None:
        self.provider = provider
        self.artifacts = CadArtifactStore()
        self.project_store = LocalProjectMetadataStore()
        self.patch_validator = CadPlanPatchValidator()

    def interpret(self, user_id: str, project_id: str, edit_request: str) -> CadEditInterpretResponse:
        self.project_store.get_project(user_id, project_id)
        plan_path = self.artifacts.plan_path(user_id, project_id)
        if not plan_path.exists():
            raise ApiError("CAD_PLAN_NOT_FOUND", "Generate a CAD plan before editing.", 404)
        plan = read_json(plan_path)
        schema_hint = {
            "clarification_needed": False,
            "questions": [],
            "summary": "Increase width and cable slot size.",
            "patch": {
                "type": "cad_plan_patch",
                "operations": [
                    {"op": "update_parameter", "path": "parameters.width_mm", "value": 90}
                ],
            },
            "warnings": [],
        }
        try:
            result = self.provider.generate_json(
                CAD_EDIT_SYSTEM_PROMPT,
                f"Current CAD plan:\n{json.dumps(plan, indent=2)}\n\nUser edit request:\n{edit_request}",
                schema_hint,
            )
        except ApiError:
            raise
        except Exception as exc:
            raise ApiError("AI_EDIT_INTERPRETATION_FAILED", "Unable to interpret CAD edit request.", 500) from exc

        if result.get("clarification_needed"):
            return CadEditInterpretResponse(
                clarification_needed=True,
                questions=result.get("questions", []),
                patch=None,
                summary=result.get("summary", "More information is needed before applying this edit."),
                warnings=result.get("warnings", []),
                requires_confirmation=True,
            )
        patch = result.get("patch")
        if not isinstance(patch, dict):
            raise ApiError("AI_EDIT_INTERPRETATION_FAILED", "AI edit response did not include a patch.", 500)
        self.patch_validator.validate(patch)
        return CadEditInterpretResponse(
            clarification_needed=False,
            questions=[],
            patch=CadPlanPatch(**patch),
            summary=result.get("summary", "CAD edit interpreted."),
            warnings=result.get("warnings", []),
            requires_confirmation=True,
        )
