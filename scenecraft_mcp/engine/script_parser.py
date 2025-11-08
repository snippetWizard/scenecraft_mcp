from typing import List, Dict

from ..models import TimeOfDay


def parse_script(script: str) -> List[Dict]:
    """
    Minimal parser: treat whole input as a single scene.
    You can later replace this with a real slugline-based parser.
    """
    text = script.strip()
    lines = text.splitlines()
    slugline = lines[0] if lines else "SCENE 1"
    summary = "Auto-generated single scene from full script."
    return [
        {
            "slugline": slugline,
            "summary": summary,
            "location": "UNKNOWN",
            "time_of_day": TimeOfDay.UNKNOWN,
            "mood": "unspecified",
            "raw_text": text,
        }
    ]
