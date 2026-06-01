from abc import ABC, abstractmethod
from pathlib import Path


class ProjectFileStore(ABC):
    @abstractmethod
    def create_project_files(self, user_id: str, project_id: str) -> Path:
        raise NotImplementedError
