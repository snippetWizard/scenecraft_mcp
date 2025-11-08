from textwrap import dedent
from typing import List

from pydantic import BaseModel

from ..models import Shot, StoryStylePreset
from ..llm.factory import get_llm_client


class ShotPlan(BaseModel):
    scene_number: int
    shots: List[Shot]


async def plan_shots(
    scene_text: str,
    scene_number: int,
    style_preset: StoryStylePreset = StoryStylePreset.YOUTUBE_SHORT,
) -> list[Shot]:
    llm = get_llm_client()
    system_prompt = _build_system_prompt(style_preset)
    user_prompt = _build_user_prompt(scene_text, scene_number)

    shot_plan = await llm.complete_json(
        system_prompt=system_prompt,
        user_prompt=user_prompt,
        response_model=ShotPlan,
    )
    return shot_plan.shots


def _build_system_prompt(style_preset: StoryStylePreset) -> str:
    base = dedent(
        """
        You are a professional storyboard artist and director of photography.
        Your job is to break a scene into a clear sequence of SHOTS.

        You MUST respond with STRICT JSON that matches the given schema, no extra commentary.

        General rules:
        - 1 scene = ~3–12 shots.
        - Use a mix of shot types (ESTABLISHING, WIDE, MEDIUM, CLOSE_UP, INSERT, POV).
        - Write concrete visual descriptions (what the camera sees).
        - Do not invent new characters that are not implied.
        - duration_seconds is a rough guess (1–5 seconds) or null.
        - mood_tags are short lowercase phrases.
        - lighting is a short phrase.
        - is_vertical_safe is true for 9:16 shorts.
        - Use shot_ids like "1A", "1B", "1C" in order.

        JSON shape:

        {
          "scene_number": <int>,
          "shots": [
            {
              "shot_id": "1A",
              "type": "CLOSE_UP",
              "camera_angle": "EYE_LEVEL",
              "movement": "STATIC",
              "description": "...",
              "dialogue_refs": [],
              "duration_seconds": 2.5,
              "mood_tags": ["tense"],
              "lighting": "cold blue laptop glow",
              "is_hook_shot": false,
              "is_vertical_safe": true,
              "text_overlay_hint": "short on-screen text"
            }
          ]
        }
        """
    )

    if style_preset == StoryStylePreset.YOUTUBE_SHORT:
        extra = dedent(
            """
            STYLE PRESET: YOUTUBE_SHORT

            - Assume vertical 9:16 framing for mobile.
            - Strong hook in the first 1–3 shots; mark them is_hook_shot = true.
            - Prefer MEDIUM, CLOSE_UP, EXTREME_CLOSE_UP for energy.
            - Suggest text_overlay_hint on hook shots (3–7 words).
            - Pacing is fast: typically 1–3 seconds per shot.
            """
        )
    elif style_preset == StoryStylePreset.CINEMATIC:
        extra = dedent(
            """
            STYLE PRESET: CINEMATIC

            - Mix wide establishing shots and close emotion shots.
            - Movement is slower and more deliberate.
            - text_overlay_hint is usually null.
            """
        )
    else:
        extra = f"\nSTYLE PRESET: {style_preset.value}\nUse your best judgement."

    return base + "\n" + extra


def _build_user_prompt(scene_text: str, scene_number: int) -> str:
    return dedent(
        f"""
        Break the following scene into a sequence of shots.

        SCENE_NUMBER: {scene_number}

        SCENE_TEXT:
        \"\"\"
        {scene_text.strip()}
        \"\"\"

        Respond with STRICT JSON only, no markdown, no comments.
        """
    )
