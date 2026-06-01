import json
import re
from typing import Any

from app.core.errors import ApiError


def parse_json_object(value: str) -> dict[str, Any]:
    try:
        parsed = json.loads(value)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", value, flags=re.DOTALL)
        if not match:
            raise ApiError(
                "AI_JSON_PARSE_FAILED",
                "AI returned malformed JSON.",
                502,
            )
        try:
            parsed = json.loads(match.group(0))
        except json.JSONDecodeError as exc:
            raise ApiError(
                "AI_JSON_PARSE_FAILED",
                "AI returned malformed JSON.",
                502,
            ) from exc

    if not isinstance(parsed, dict):
        raise ApiError("AI_JSON_PARSE_FAILED", "AI response JSON must be an object.", 502)
    return parsed
