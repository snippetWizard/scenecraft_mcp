from __future__ import annotations

from enum import Enum
from typing import List, Optional, Tuple

from pydantic import BaseModel, Field


class ShotType(str, Enum):
    ESTABLISHING = "ESTABLISHING"
    WIDE = "WIDE"
    MEDIUM = "MEDIUM"
    CLOSE_UP = "CLOSE_UP"
    EXTREME_CLOSE_UP = "EXTREME_CLOSE_UP"
    OVER_SHOULDER = "OVER_SHOULDER"
    INSERT = "INSERT"
    POV = "POV"
    OTHER = "OTHER"


class CameraAngle(str, Enum):
    EYE_LEVEL = "EYE_LEVEL"
    HIGH_ANGLE = "HIGH_ANGLE"
    LOW_ANGLE = "LOW_ANGLE"
    DUTCH = "DUTCH"
    BIRD_EYE = "BIRD_EYE"
    WORM_EYE = "WORM_EYE"
    OVER_SHOULDER = "OVER_SHOULDER"
    OTHER = "OTHER"


class CameraMovement(str, Enum):
    STATIC = "STATIC"
    PAN_LEFT = "PAN_LEFT"
    PAN_RIGHT = "PAN_RIGHT"
    TILT_UP = "TILT_UP"
    TILT_DOWN = "TILT_DOWN"
    DOLLY_IN = "DOLLY_IN"
    DOLLY_OUT = "DOLLY_OUT"
    TRACKING = "TRACKING"
    HANDHELD = "HANDHELD"
    CRANE = "CRANE"
    ZOOM_IN = "ZOOM_IN"
    ZOOM_OUT = "ZOOM_OUT"
    OTHER = "OTHER"


class TimeOfDay(str, Enum):
    DAY = "DAY"
    NIGHT = "NIGHT"
    DAWN = "DAWN"
    DUSK = "DUSK"
    UNKNOWN = "UNKNOWN"


class StoryStylePreset(str, Enum):
    CINEMATIC = "cinematic"
    YOUTUBE_SHORT = "youtube_short"
    VLOG = "vlog"
    ANIME = "anime"
    DOCUMENTARY = "documentary"


class DialogueRef(BaseModel):
    character: str = Field(..., description="Character speaking.")
    lines: List[str] = Field(default_factory=list)
    script_line_range: Optional[Tuple[int, int]] = None


class Shot(BaseModel):
    shot_id: str = Field(..., description="Human-friendly id, e.g. '1A'.")
    type: ShotType
    camera_angle: CameraAngle = CameraAngle.EYE_LEVEL
    movement: CameraMovement = CameraMovement.STATIC
    description: str
    dialogue_refs: List[DialogueRef] = Field(default_factory=list)
    duration_seconds: Optional[float] = Field(default=None, ge=0)
    mood_tags: List[str] = Field(default_factory=list)
    lighting: Optional[str] = None

    # Shorts-specific
    is_hook_shot: bool = False
    is_vertical_safe: bool = True
    text_overlay_hint: Optional[str] = None


class Scene(BaseModel):
    scene_number: int = Field(..., ge=1)
    slugline: str
    summary: str
    location: str
    time_of_day: TimeOfDay = TimeOfDay.UNKNOWN
    mood: str = ""
    raw_text: str
    shots: List[Shot] = Field(default_factory=list)


class Storyboard(BaseModel):
    project_id: str
    version: str = "1.0"
    scenes: List[Scene] = Field(default_factory=list)

    @property
    def total_shots(self) -> int:
        return sum(len(s.shots) for s in self.scenes)
