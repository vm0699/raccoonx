from typing import Any

from app.core.logging import error_log, generation_log
from app.core.paths import user_projects_root
from app.models.cad_plan import CadPlan, CadPlanValidationRequest, CadPlanValidationResponse
from app.models.common import ValidationIssue
from app.services.cad.allowed_operations import ALLOWED_OPERATIONS
from app.services.storage.local_project_metadata_store import (
    LocalProjectMetadataStore,
    iso_now,
    write_json,
)


class CadPlanValidator:
    def __init__(self) -> None:
        self.project_store = LocalProjectMetadataStore()

    def validate(self, request: CadPlanValidationRequest) -> CadPlanValidationResponse:
        return self.validate_plan(
            user_id=request.user_id,
            project_id=request.project_id,
            plan=request.plan,
            save=request.save,
        )

    def validate_plan(
        self,
        user_id: str,
        project_id: str | None,
        plan: CadPlan,
        save: bool,
    ) -> CadPlanValidationResponse:
        errors: list[ValidationIssue] = []
        warnings: list[ValidationIssue] = []

        if project_id:
            self.project_store.get_project(user_id, project_id)

        if not plan.project_name.strip():
            errors.append(ValidationIssue(field="project_name", message="Project name is required."))
        if plan.units != "mm":
            errors.append(ValidationIssue(field="units", message="Only mm units are supported in MVP1."))
        if not plan.object_type.strip():
            errors.append(ValidationIssue(field="object_type", message="Object type is required."))
        if not isinstance(plan.parameters, dict):
            errors.append(ValidationIssue(field="parameters", message="Parameters must be an object."))
        if not plan.features:
            errors.append(ValidationIssue(field="features", message="At least one CAD feature is required."))

        feature_names: set[str] = set()
        for index, feature in enumerate(plan.features):
            self._validate_feature(feature, index, feature_names, errors, warnings)

        for export_format in plan.exports:
            if export_format not in {"STEP", "STL"}:
                errors.append(
                    ValidationIssue(
                        field="exports",
                        message=f"Unsupported export format for MVP1: {export_format}",
                    )
                )

        saved = False
        if not errors and project_id and save:
            project_root = user_projects_root(user_id) / project_id
            write_json(project_root / "cad" / "plan.json", plan.model_dump())
            self.project_store.update_project(
                user_id,
                project_id,
                {
                    "updated_at": iso_now(),
                    "current_phase": "cad_plan_generated",
                    "cad": {
                        "has_plan": True,
                        "has_script": False,
                        "has_step": False,
                        "has_stl": False,
                    },
                },
            )
            generation_log(user_id, project_id, "CAD plan validation passed and plan saved.")
            saved = True
        elif errors and project_id:
            error_log(user_id, project_id, f"CAD plan validation failed: {[e.model_dump() for e in errors]}")

        return CadPlanValidationResponse(
            valid=not errors,
            errors=errors,
            warnings=warnings,
            saved=saved,
        )

    def _validate_feature(
        self,
        feature: dict[str, Any],
        index: int,
        feature_names: set[str],
        errors: list[ValidationIssue],
        warnings: list[ValidationIssue],
    ) -> None:
        field_prefix = f"features[{index}]"
        operation = feature.get("type") or feature.get("operation")
        if not operation:
            errors.append(ValidationIssue(field=f"{field_prefix}.type", message="Feature type is required."))
            return
        if operation not in ALLOWED_OPERATIONS:
            errors.append(
                ValidationIssue(
                    field=f"{field_prefix}.type",
                    message=f"Unsupported CAD operation: {operation}",
                )
            )

        name = feature.get("name")
        if isinstance(name, str) and name:
            feature_names.add(name)

        if operation in {"box", "cut_slot"}:
            self._validate_dimensions(feature.get("dimensions"), field_prefix, ["width", "depth", "height"], errors)
        elif operation in {"cylinder", "cut_hole"}:
            self._validate_dimensions(feature.get("dimensions"), field_prefix, ["radius", "height"], errors)
            dims = feature.get("dimensions", {})
            if isinstance(dims, dict) and "diameter" in dims:
                self._validate_positive(dims.get("diameter"), f"{field_prefix}.dimensions.diameter", errors)
        elif operation == "sphere":
            self._validate_dimensions(feature.get("dimensions"), field_prefix, ["radius"], errors)
        elif operation in {"fillet", "chamfer"}:
            self._validate_positive(feature.get("radius") or feature.get("distance"), f"{field_prefix}.radius", errors)
        elif operation in {"shell", "mirror", "linear_pattern", "circular_pattern", "extrude"}:
            warnings.append(
                ValidationIssue(
                    field=f"{field_prefix}.type",
                    message=f"{operation} is allowed but has limited generator support in MVP1.",
                )
            )

        if "position" in feature:
            self._validate_vector_object(feature["position"], f"{field_prefix}.position", errors)
        if "rotation" in feature:
            self._validate_vector_object(feature["rotation"], f"{field_prefix}.rotation", errors)

        target = feature.get("target")
        if target and target not in feature_names and target not in {"all_outer_edges", "final"}:
            warnings.append(
                ValidationIssue(
                    field=f"{field_prefix}.target",
                    message=f"Target '{target}' has not been defined before this operation; final shape may be used.",
                )
            )

    def _validate_dimensions(
        self,
        dimensions: Any,
        field_prefix: str,
        required_keys: list[str],
        errors: list[ValidationIssue],
    ) -> None:
        if not isinstance(dimensions, dict):
            errors.append(ValidationIssue(field=f"{field_prefix}.dimensions", message="Dimensions object is required."))
            return
        for key in required_keys:
            if key in dimensions:
                self._validate_positive(dimensions[key], f"{field_prefix}.dimensions.{key}", errors)
        if not any(key in dimensions for key in required_keys):
            errors.append(
                ValidationIssue(
                    field=f"{field_prefix}.dimensions",
                    message=f"At least one of these dimensions is required: {', '.join(required_keys)}.",
                )
            )

    def _validate_vector_object(self, value: Any, field: str, errors: list[ValidationIssue]) -> None:
        if not isinstance(value, dict):
            errors.append(ValidationIssue(field=field, message="Vector must be an object with x, y, z."))
            return
        for axis in ["x", "y", "z"]:
            axis_value = value.get(axis, 0)
            if not isinstance(axis_value, (int, float)) or isinstance(axis_value, bool):
                errors.append(ValidationIssue(field=f"{field}.{axis}", message="Vector values must be numbers."))

    def _validate_positive(self, value: Any, field: str, errors: list[ValidationIssue]) -> None:
        if not isinstance(value, (int, float)) or isinstance(value, bool) or value <= 0:
            errors.append(ValidationIssue(field=field, message="Value must be a positive number."))
