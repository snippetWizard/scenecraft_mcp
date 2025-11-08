import httpx
from typing import TypeVar

from pydantic import BaseModel, ValidationError

from .base import LLMClient
from ..config import OLLAMA_BASE_URL, OLLAMA_MODEL

T = TypeVar("T", bound=BaseModel)


class OllamaClient(LLMClient):
    """
    Ollama /api/chat client.
    Requires:
      ollama serve
      ollama pull llama3  (or your chosen model)
    """

    def __init__(self, model: str | None = None, base_url: str | None = None):
        self.model = model or OLLAMA_MODEL
        self.base_url = base_url or OLLAMA_BASE_URL
        self._client = httpx.AsyncClient(timeout=120)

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
                {
                    "role": "user",
                    "content": user_prompt + "\n\nReturn ONLY valid JSON.",
                },
            ],
            "stream": False,
        }
        resp = await self._client.post(
            f"{self.base_url}/api/chat",
            json=payload,
        )
        resp.raise_for_status()
        data = resp.json()
        content = data["message"]["content"]

        json_str = self._extract_json(content)
        try:
            return response_model.model_validate_json(json_str)
        except ValidationError as e:
            raise RuntimeError(f"Ollama JSON parse failed: {e}\nRaw: {json_str}")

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
            "stream": False,
        }
        resp = await self._client.post(
            f"{self.base_url}/api/chat",
            json=payload,
        )
        resp.raise_for_status()
        data = resp.json()
        return data["message"]["content"]

    @staticmethod
    def _extract_json(raw: str) -> str:
        raw = raw.strip()
        start = raw.find("{")
        end = raw.rfind("}")
        if start != -1 and end != -1:
            return raw[start : end + 1]
        return raw
