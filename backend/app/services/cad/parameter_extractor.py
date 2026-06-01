from typing import Any

from app.models.parameter import EditableParameter


class ParameterExtractor:
    def extract(self, plan: dict[str, Any]) -> list[EditableParameter]:
        parameters: list[EditableParameter] = []
        for key, value in plan.get("parameters", {}).items():
            parameters.append(
                EditableParameter(
                    id=key,
                    label=self._label(key),
                    value=value,
                    unit=self._unit(key),
                    type=self._type(value),
                    min=0 if isinstance(value, (int, float)) and not isinstance(value, bool) else None,
                    max=self._max(key),
                    source=f"plan.parameters.{key}",
                    editable=True,
                )
            )
        for feature in plan.get("features", []):
            name = feature.get("name")
            dims = feature.get("dimensions", {})
            if not name or not isinstance(dims, dict):
                continue
            for dimension, value in dims.items():
                if isinstance(value, (int, float)) and not isinstance(value, bool):
                    param_id = f"feature.{name}.dimensions.{dimension}"
                    parameters.append(
                        EditableParameter(
                            id=param_id,
                            label=f"{self._label(name)} {self._label(dimension)}",
                            value=value,
                            unit="mm",
                            type="number",
                            min=1,
                            max=1000,
                            source=param_id,
                            editable=True,
                        )
                    )
        return parameters

    def _label(self, key: str) -> str:
        cleaned = key.replace("_mm", "").replace("_deg", "").replace("_", " ")
        return cleaned.title()

    def _unit(self, key: str) -> str | None:
        if key.endswith("_mm") or "radius" in key or "width" in key or "height" in key or "depth" in key:
            return "mm"
        if key.endswith("_deg") or "angle" in key:
            return "deg"
        return None

    def _type(self, value: Any) -> str:
        if isinstance(value, bool):
            return "boolean"
        if isinstance(value, (int, float)):
            return "number"
        return "text"

    def _max(self, key: str) -> float | None:
        if key.endswith("_deg") or "angle" in key:
            return 85
        if key.endswith("_mm") or "width" in key or "height" in key or "depth" in key:
            return 1000
        return None
