from __future__ import annotations

from pathlib import Path
from typing import Iterable, Dict, Any

from moviepy import ImageClip, concatenate_videoclips


def assemble_video(
    frames: Iterable[Dict[str, Any]],
    output_path: Path,
    fps: int = 24,
    size: tuple[int, int] = (608, 1080),
) -> Path:
    """
    Assemble a list of frames into a vertical MP4.

    frames: iterable of dicts like:
      {
        "image_path": Path,
        "duration": float,  # seconds
      }
    """
    clips = []
    for f in frames:
        img_path: Path = f["image_path"]
        duration: float = float(f["duration"])

        clip = (
            ImageClip(str(img_path))
            .resize(newsize=size)
            .set_duration(duration)
        )
        clips.append(clip)

    if not clips:
        raise ValueError("No frames provided to assemble_video")

    final = concatenate_videoclips(clips, method="compose")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    final.write_videofile(str(output_path), fps=fps)
    return output_path
