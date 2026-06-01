from typing import Any

from pydantic import ValidationError

from app.core.errors import ApiError
from app.core.logging import error_log, generation_log
from app.models.cad_plan import CadPlan
from app.models.parameter import ParameterUpdateResponse
from app.services.cad.cad_artifact_store import CadArtifactStore
from app.services.cad.cad_plan_patcher import CadPlanPatcher
from app.services.cad.cad_plan_patch_validator import CadPlanPatchValidator
from app.services.cad.cad_plan_validator import CadPlanValidator
from app.services.cad.freecad_runner import FreeCadRunner
from app.services.cad.freecad_script_generator import FreeCadScriptGenerator
from app.services.cad.parameter_updater import ParameterUpdater
from app.services.revisions.revision_snapshot import RevisionSnapshot
from app.services.storage.local_project_metadata_store import (
    LocalProjectMetadataStore,
    iso_now,
    read_json,
    write_json,
)


class CadEditingService:
    def __init__(self) -> None:
        self.artifacts = CadArtifactStore()
        self.project_store = LocalProjectMetadataStore()
        self.validator = CadPlanValidator()
        self.parameter_updater = ParameterUpdater()
        self.patch_validator = CadPlanPatchValidator()
        self.patcher = CadPlanPatcher()
        self.snapshot = RevisionSnapshot()
        self.script_generator = FreeCadScriptGenerator()
        self.runner = FreeCadRunner()

    def update_parameters(
        self,
        user_id: str,
        project_id: str,
        updates: dict[str, Any],
        regenerate: bool,
    ) -> ParameterUpdateResponse:
        self.project_store.get_project(user_id, project_id)
        plan = self._load_plan(user_id, project_id)
        generation_log(user_id, project_id, "Parameter update started.")
        updated_plan = self.parameter_updater.apply(plan, updates)
        cad_plan = self._validated_plan(user_id, project_id, updated_plan)
        revision = self.snapshot.create(user_id, project_id, "parameter_update")
        write_json(self.artifacts.plan_path(user_id, project_id), cad_plan.model_dump())
        outputs = self._regenerate(user_id, project_id) if regenerate else None
        self._mark_project_regenerated(user_id, project_id)
        generation_log(user_id, project_id, "Parameter update completed.")
        return ParameterUpdateResponse(
            status="success",
            project_id=project_id,
            revision=revision,
            updated_parameters=updates,
            regenerated=regenerate,
            outputs=outputs,
        )

    def apply_patch(
        self,
        user_id: str,
        project_id: str,
        edit_request: str,
        patch: dict[str, Any],
        regenerate: bool,
    ) -> dict[str, Any]:
        self.project_store.get_project(user_id, project_id)
        self.patch_validator.validate(patch)
        plan = self._load_plan(user_id, project_id)
        generation_log(user_id, project_id, "AI edit patch apply started.")
        updated_plan = self.patcher.apply(plan, patch)
        cad_plan = self._validated_plan(user_id, project_id, updated_plan)
        revision = self.snapshot.create(
            user_id,
            project_id,
            "ai_edit",
            edit_request=edit_request,
            edit_patch=patch,
        )
        write_json(self.artifacts.plan_path(user_id, project_id), cad_plan.model_dump())
        outputs = self._regenerate(user_id, project_id) if regenerate else None
        self._mark_project_regenerated(user_id, project_id)
        generation_log(user_id, project_id, "AI edit applied.")
        return {
            "status": "success",
            "summary": "Edit applied and CAD regenerated." if regenerate else "Edit applied.",
            "revision": revision,
            "outputs": outputs,
        }

    def _load_plan(self, user_id: str, project_id: str) -> dict[str, Any]:
        plan_path = self.artifacts.plan_path(user_id, project_id)
        if not plan_path.exists():
            raise ApiError("CAD_PLAN_NOT_FOUND", "Generate a CAD model first to edit parameters.", 404)
        return read_json(plan_path)

    def _validated_plan(self, user_id: str, project_id: str, plan: dict[str, Any]) -> CadPlan:
        try:
            cad_plan = CadPlan(**plan)
        except ValidationError as exc:
            error_log(user_id, project_id, f"CAD plan validation failed after edit: {exc}")
            raise ApiError(
                "CAD_PLAN_VALIDATION_FAILED",
                "Edited CAD plan does not match the CAD plan schema.",
                400,
                {"errors": exc.errors()},
            ) from exc
        validation = self.validator.validate_plan(user_id, project_id, cad_plan, save=False)
        if not validation.valid:
            error_log(
                user_id,
                project_id,
                f"CAD plan validation failed after edit: {[error.model_dump() for error in validation.errors]}",
            )
            raise ApiError(
                "CAD_PLAN_VALIDATION_FAILED",
                "Edited CAD plan failed validation.",
                400,
                {"errors": [error.model_dump() for error in validation.errors]},
            )
        return cad_plan

    def _regenerate(self, user_id: str, project_id: str) -> dict[str, Any]:
        self.script_generator.generate(user_id, project_id)
        outputs = self.runner.run(user_id, project_id, ["STEP", "STL"])
        return outputs.model_dump()

    def _mark_project_regenerated(self, user_id: str, project_id: str) -> None:
        project = self.project_store.get_project(user_id, project_id)
        revision_count = len(list((self.artifacts.project_root(user_id, project_id) / "revisions").glob("rev_*")))
        self.project_store.update_project(
            user_id,
            project_id,
            {
                "current_phase": "cad_regenerated",
                "updated_at": iso_now(),
                "revision_count": revision_count,
                "learning_memory_stale": True,
                "cad": project.cad.model_dump(),
            },
        )
