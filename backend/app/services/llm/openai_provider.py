from typing import Any

from openai import OpenAI

from app.core.config import settings
from app.core.errors import ApiError
from app.services.ai.json_utils import parse_json_object
from app.services.llm.base import LLMProvider


class OpenAIProvider(LLMProvider):
    def __init__(self) -> None:
        if not settings.openai_api_key:
            self.client: OpenAI | None = None
        else:
            self.client = OpenAI(api_key=settings.openai_api_key)
        self.model = settings.openai_model

    def generate_json(
        self,
        system_prompt: str,
        user_prompt: str,
        schema_hint: dict[str, Any],
    ) -> dict[str, Any]:
        if not self.client:
            raise ApiError(
                "OPENAI_API_KEY_MISSING",
                "OpenAI API key is not configured.",
                400,
            )

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {
                    "role": "user",
                    "content": f"{user_prompt}\n\nReturn JSON matching this shape:\n{schema_hint}",
                },
            ],
            response_format={"type": "json_object"},
            temperature=0.35,
        )
        content = response.choices[0].message.content or ""
        return parse_json_object(content)

    def generate_text(self, system_prompt: str, user_prompt: str) -> str:
        if not self.client:
            raise ApiError(
                "OPENAI_API_KEY_MISSING",
                "OpenAI API key is not configured.",
                400,
            )

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.35,
        )
        return response.choices[0].message.content or ""

    def generate_vision_json(
        self,
        system_prompt: str,
        user_prompt: str,
        image_base64: str,
        mime_type: str,
        schema_hint: dict[str, Any],
    ) -> dict[str, Any]:
        if not self.client:
            raise ApiError(
                "OPENAI_API_KEY_MISSING",
                "OpenAI API key is not configured.",
                400,
            )

        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_prompt},
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": f"{user_prompt}\n\nReturn JSON matching this shape:\n{schema_hint}",
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:{mime_type};base64,{image_base64}",
                            },
                        },
                    ],
                },
            ],
            response_format={"type": "json_object"},
            temperature=0.25,
        )
        content = response.choices[0].message.content or ""
        return parse_json_object(content)
