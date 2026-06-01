from typing import Any


class RevisionDiff:
    def summarize(self, before: dict[str, Any], after: dict[str, Any]) -> dict[str, Any]:
        return {
            "parameter_changes": {
                key: {"before": before.get("parameters", {}).get(key), "after": value}
                for key, value in after.get("parameters", {}).items()
                if before.get("parameters", {}).get(key) != value
            }
        }
