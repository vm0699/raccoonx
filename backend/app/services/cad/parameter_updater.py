from copy import deepcopy
from typing import Any

from app.core.errors import ApiError


class ParameterUpdater:
    def apply(self, plan: dict[str, Any], updates: dict[str, Any]) -> dict[str, Any]:
        updated = deepcopy(plan)
        for key, value in updates.items():
            self._validate_value(key, value)
            if key.startswith("feature."):
                self._apply_feature_update(updated, key, value)
            else:
                updated.setdefault("parameters", {})[key] = value
                self._sync_common_dimensions(updated, key, value)
        return updated

    def _validate_value(self, key: str, value: Any) -> None:
        if isinstance(value, bool):
            return
        if isinstance(value, (int, float)):
            if value <= 0 and not ("angle" in key or key.endswith("_deg")):
                raise ApiError("INVALID_PARAMETER_UPDATE", f"Parameter {key} must be positive.", 400)
            if ("angle" in key or key.endswith("_deg")) and not 0 <= value <= 85:
                raise ApiError("INVALID_PARAMETER_UPDATE", f"Parameter {key} must be between 0 and 85 degrees.", 400)
            return
        if not isinstance(value, str):
            raise ApiError("INVALID_PARAMETER_UPDATE", f"Parameter {key} has an unsupported value type.", 400)

    def _apply_feature_update(self, plan: dict[str, Any], key: str, value: Any) -> None:
        parts = key.split(".")
        if len(parts) != 4 or parts[2] != "dimensions":
            raise ApiError("INVALID_PARAMETER_UPDATE", f"Unsupported feature parameter path: {key}", 400)
        feature_name = parts[1]
        dimension = parts[3]
        for feature in plan.get("features", []):
            if feature.get("name") == feature_name:
                feature.setdefault("dimensions", {})[dimension] = value
                return
        raise ApiError("INVALID_PARAMETER_UPDATE", f"Feature not found: {feature_name}", 400)

    def _sync_common_dimensions(self, plan: dict[str, Any], key: str, value: Any) -> None:
        if not isinstance(value, (int, float)) or isinstance(value, bool):
            return
        dimension = None
        if key.startswith("width"):
            dimension = "width"
        elif key.startswith("height"):
            dimension = "height"
        elif key.startswith("depth"):
            dimension = "depth"
        elif key.startswith("thickness"):
            dimension = "height"
        if not dimension:
            return
        for feature in plan.get("features", []):
            dims = feature.get("dimensions")
            if isinstance(dims, dict) and dimension in dims:
                dims[dimension] = value
