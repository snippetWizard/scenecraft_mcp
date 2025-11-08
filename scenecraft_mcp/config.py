import os
from enum import Enum
from dotenv import load_dotenv, find_dotenv

# --- 1️⃣ Load .env file automatically ---
load_dotenv(find_dotenv())  # looks for .env in current or parent dirs


class LLMProvider(str, Enum):
    OPENAI = "openai"
    OLLAMA = "ollama"
    MOCK = "mock"  # offline stub for local runs


# --- 2️⃣ Read from .env or fallback defaults ---
LLM_PROVIDER: LLMProvider = LLMProvider(
    os.getenv("LLM_PROVIDER", "openai").lower()
)

# Models
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3")

# Credentials / URLs
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434")

# (Optional) You can also keep latency or debug flags here
LOW_LATENCY_MODE = os.getenv("LOW_LATENCY_MODE", "true").lower() == "true"
