from copy import deepcopy
from typing import Any

from app.core.errors import ApiError


class CadPlanPatcher:
    def apply(self, plan: dict[str, Any], patch: dict[str, Any]) -> dict[str, Any]:
        updated = deepcopy(plan)
        for operation in patch.get("operations", []):
            op = operation.get("op")
            if op == "update_parameter":
                key = operation["path"].split(".", 1)[1]
                updated.setdefault("parameters", {})[key] = operation.get("value")
            elif op == "update_feature_dimension":
                feature = self._feature(updated, operation.get("feature_name"))
                feature.setdefault("dimensions", {})[operation["dimension"]] = operation.get("value")
            elif op == "update_feature_position":
                feature = self._feature(updated, operation.get("feature_name"))
                feature.setdefault("position", {})[operation["axis"]] = operation.get("value")
            elif op == "update_feature_rotation":
                feature = self._feature(updated, operation.get("feature_name"))
                feature.setdefault("rotation", {})[operation["axis"]] = operation.get("value")
            elif op == "update_fillet_radius":
                feature = self._feature(updated, operation.get("feature_name"), allow_missing=True)
                if feature is None:
                    for candidate in updated.get("features", []):
                        if candidate.get("type") == "fillet":
                            feature = candidate
                            break
                if feature is None:
                    raise ApiError("PATCH_VALIDATION_FAILED", "No fillet feature found to update.", 400)
                feature["radius"] = operation.get("value")
            elif op == "add_simple_feature":
                updated.setdefault("features", []).append(operation["feature"])
        return updated

    def _feature(self, plan: dict[str, Any], name: str | None, allow_missing: bool = False) -> dict[str, Any] | None:
        for feature in plan.get("features", []):
            if feature.get("name") == name:
                return feature
        if allow_missing:
            return None
        raise ApiError("PATCH_VALIDATION_FAILED", f"Feature not found: {name}", 400)
