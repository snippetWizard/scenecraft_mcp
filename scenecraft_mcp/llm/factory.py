from functools import lru_cache

from ..config import LLM_PROVIDER, LLMProvider
from .base import LLMClient
from .openai_client import OpenAIClient
from .ollama_client import OllamaClient
from .mock_client import MockLLMClient


@lru_cache(maxsize=1)
def get_llm_client() -> LLMClient:
    if LLM_PROVIDER == LLMProvider.OPENAI:
        return OpenAIClient()
    if LLM_PROVIDER == LLMProvider.OLLAMA:
        return OllamaClient()
    if LLM_PROVIDER == LLMProvider.MOCK:
        return MockLLMClient()
    raise ValueError(f"Unsupported LLM provider: {LLM_PROVIDER}")
