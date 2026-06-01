from typing import Any

from app.services.llm.base import LLMProvider


class ClaudeProviderPlaceholder(LLMProvider):
    def generate_json(
        self,
        system_prompt: str,
        user_prompt: str,
        schema_hint: dict[str, Any],
    ) -> dict[str, Any]:
        raise NotImplementedError("Claude provider is not implemented in MVP1.")

    def generate_text(self, system_prompt: str, user_prompt: str) -> str:
        raise NotImplementedError("Claude provider is not implemented in MVP1.")

    def generate_vision_json(
        self,
        system_prompt: str,
        user_prompt: str,
        image_base64: str,
        mime_type: str,
        schema_hint: dict[str, Any],
    ) -> dict[str, Any]:
        raise NotImplementedError("Claude vision provider is not implemented in MVP1.")
