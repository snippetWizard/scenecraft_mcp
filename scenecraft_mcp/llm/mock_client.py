import re
from typing import TypeVar, List

from pydantic import BaseModel

from .base import LLMClient
from ..models import (
    Shot,
    ShotType,
    CameraAngle,
    CameraMovement,
)

T = TypeVar("T", bound=BaseModel)


class MockLLMClient(LLMClient):
    """
    Offline mock LLM that synthesizes a simple, valid response.
    Used to run examples without network or API keys.
    """

    async def complete_json(
        self,
        system_prompt: str,
        user_prompt: str,
        response_model: type[T],
    ) -> T:
        scene_number = _parse_scene_number(user_prompt) or 1
        scene_text = _parse_scene_text(user_prompt)

        # Derive 4-6 shots based on the text length
        base_id = chr(ord("A"))
        sentences = _split_sentences(scene_text) or [scene_text.strip()[:80]]
        # Cap to a reasonable range for the demo
        target_count = max(4, min(6, len(sentences)))

        shots: List[Shot] = []
        for i in range(target_count):
            shot_id = f"{scene_number}{chr(ord('A') + i)}"
            text = sentences[i % len(sentences)].strip()
            shots.append(
                Shot(
                    shot_id=shot_id,
                    type=(
                        ShotType.CLOSE_UP if i in (1, 2) else ShotType.MEDIUM if i % 3 == 0 else ShotType.WIDE
                    ),
                    camera_angle=CameraAngle.EYE_LEVEL,
                    movement=CameraMovement.STATIC,
                    description=text or "A relevant visual derived from the scene.",
                    duration_seconds=2.0 + (i % 3) * 0.5,
                    mood_tags=["calm"] if i == 0 else ["tense"] if i == 1 else ["reflective"],
                    lighting="soft laptop glow" if "laptop" in scene_text.lower() else "neutral",
                    is_hook_shot=i < 2,
                    is_vertical_safe=True,
                    text_overlay_hint=(
                        "Deployment failed" if i == 0 and "Deployment" in scene_text else None
                    ),
                )
            )

        return response_model(scene_number=scene_number, shots=shots)

    async def complete_text(
        self,
        system_prompt: str,
        user_prompt: str,
        max_tokens: int = 1024,
    ) -> str:
        return "Mock response: this is a placeholder text completion."


def _parse_scene_number(user_prompt: str) -> int | None:
    m = re.search(r"SCENE_NUMBER:\s*(\d+)", user_prompt)
    if m:
        try:
            return int(m.group(1))
        except ValueError:
            return None
    return None


def _parse_scene_text(user_prompt: str) -> str:
    # Extract text within triple quotes if present
    m = re.search(r"\"\"\"(.*?)\"\"\"", user_prompt, re.DOTALL)
    if m:
        return m.group(1).strip()
    return user_prompt


def _split_sentences(text: str) -> List[str]:
    # Simple sentence splitter; good enough for mock
    parts = re.split(r"(?<=[.!?])\s+", text.strip())
    return [p for p in parts if p]

