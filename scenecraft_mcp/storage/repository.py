from abc import ABC, abstractmethod

from ..models import Storyboard


class StoryboardRepository(ABC):
    @abstractmethod
    def save_storyboard(self, storyboard: Storyboard) -> None:
        ...

    @abstractmethod
    def load_storyboard(self, project_id: str) -> Storyboard:
        ...
