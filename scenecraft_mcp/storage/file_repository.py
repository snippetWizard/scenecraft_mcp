import json
from pathlib import Path

from pydantic import ValidationError

from .repository import StoryboardRepository
from ..models import Storyboard
from ..utils.ids import generate_project_id


class FileStoryboardRepository(StoryboardRepository):
    def __init__(self, root: Path | None = None):
        self.root = root or Path.home() / ".scenecraft_mcp" / "projects"
        self.root.mkdir(parents=True, exist_ok=True)

    def _path_for(self, project_id: str) -> Path:
        return self.root / f"{project_id}.json"

    def save_storyboard(self, storyboard: Storyboard) -> None:
        path = self._path_for(storyboard.project_id)
        with path.open("w", encoding="utf-8") as f:
            json.dump(storyboard.model_dump(), f, indent=2)

    def load_storyboard(self, project_id: str) -> Storyboard:
        path = self._path_for(project_id)
        if not path.exists():
            raise FileNotFoundError(f"No storyboard for id {project_id}")

        data = json.loads(path.read_text(encoding="utf-8"))
        try:
            return Storyboard.model_validate(data)
        except ValidationError as e:
            raise RuntimeError(f"Corrupt storyboard JSON: {e}")


def create_new_storyboard_id() -> str:
    return generate_project_id()
