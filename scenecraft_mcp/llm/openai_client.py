import json
from typing import TypeVar

import httpx
from pydantic import BaseModel, ValidationError

from .base import LLMClient
from ..config import OPENAI_API_KEY, OPENAI_MODEL

T = TypeVar("T", bound=BaseModel)


class OpenAIClient(LLMClient):
    """
    OpenAI via raw HTTP (chat completions).
    """

    def __init__(self, model: str | None = None):
        if not OPENAI_API_KEY:
            raise RuntimeError("OPENAI_API_KEY is not set")
        self.model = model or OPENAI_MODEL
        self._client = httpx.AsyncClient(timeout=60)

    async def complete_json(
        self,
        system_prompt: str,
        user_prompt: str,
        response_model: type[T],
    ) -> T:
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": 0.4,
        }
        resp = await self._client.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {OPENAI_API_KEY}"},
            json=payload,
        )
        resp.raise_for_status()
        data = resp.json()
        content = data["choices"][0]["message"]["content"]

        json_str = self._extract_json(content)
        try:
            return response_model.model_validate_json(json_str)
        except ValidationError as e:
            raise RuntimeError(f"OpenAI JSON parse failed: {e}\nRaw: {json_str}")

    async def complete_text(
        self,
        system_prompt: str,
        user_prompt: str,
        max_tokens: int = 1024,
    ) -> str:
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "max_tokens": max_tokens,
            "temperature": 0.7,
        }
        resp = await self._client.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {OPENAI_API_KEY}"},
            json=payload,
        )
        resp.raise_for_status()
        data = resp.json()
        return data["choices"][0]["message"]["content"]

    @staticmethod
    def _extract_json(raw: str) -> str:
        raw = raw.strip()
        start = raw.find("{")
        end = raw.rfind("}")
        if start != -1 and end != -1:
            return raw[start : end + 1]
        return raw
