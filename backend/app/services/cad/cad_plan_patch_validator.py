import re
from typing import Any

from app.core.errors import ApiError
from app.services.cad.allowed_operations import ALLOWED_OPERATIONS

ALLOWED_PATCH_OPS = {
    "update_parameter",
    "update_feature_dimension",
    "update_feature_position",
    "update_feature_rotation",
    "update_fillet_radius",
    "add_simple_feature",
}


class CadPlanPatchValidator:
    def validate(self, patch: dict[str, Any]) -> None:
        if patch.get("type") != "cad_plan_patch":
            raise ApiError("PATCH_VALIDATION_FAILED", "Patch type must be cad_plan_patch.", 400)
        operations = patch.get("operations")
        if not isinstance(operations, list) or not operations:
            raise ApiError("PATCH_VALIDATION_FAILED", "Patch must include at least one operation.", 400)
        for operation in operations:
            self._validate_operation(operation)

    def _validate_operation(self, operation: dict[str, Any]) -> None:
        op = operation.get("op")
        if op not in ALLOWED_PATCH_OPS:
            raise ApiError("PATCH_VALIDATION_FAILED", f"Unsupported patch operation: {op}", 400)
        if op == "update_parameter":
            path = operation.get("path", "")
            if not isinstance(path, str) or not path.startswith("parameters."):
                raise ApiError("PATCH_VALIDATION_FAILED", "Parameter patch path must start with parameters.", 400)
            self._validate_value(operation.get("value"))
        elif op in {"update_feature_dimension", "update_feature_position", "update_feature_rotation"}:
            self._validate_name(operation.get("feature_name"))
            self._validate_value(operation.get("value"))
        elif op == "update_fillet_radius":
            self._validate_value(operation.get("value"))
        elif op == "add_simple_feature":
            feature = operation.get("feature")
            if not isinstance(feature, dict) or feature.get("type") not in ALLOWED_OPERATIONS:
                raise ApiError("PATCH_VALIDATION_FAILED", "Added feature uses an unsupported CAD operation.", 400)
            self._validate_name(feature.get("name"))

    def _validate_name(self, name: Any) -> None:
        if not isinstance(name, str) or not re.match(r"^[A-Za-z0-9_-]+$", name):
            raise ApiError("PATCH_VALIDATION_FAILED", "Feature name must be safe.", 400)

    def _validate_value(self, value: Any) -> None:
        if not isinstance(value, (int, float, str, bool)) or isinstance(value, bool) and False:
            raise ApiError("PATCH_VALIDATION_FAILED", "Patch value has an unsupported type.", 400)
        if isinstance(value, (int, float)) and not isinstance(value, bool) and value < 0:
            raise ApiError("PATCH_VALIDATION_FAILED", "Patch numeric values cannot be negative.", 400)
