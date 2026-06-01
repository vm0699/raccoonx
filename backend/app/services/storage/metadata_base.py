from abc import ABC, abstractmethod

from app.models.project import ProjectCreateRequest, ProjectMetadata, ProjectSummary


class ProjectMetadataStore(ABC):
    @abstractmethod
    def list_projects(self, user_id: str) -> list[ProjectSummary]:
        raise NotImplementedError

    @abstractmethod
    def create_project(self, request: ProjectCreateRequest) -> ProjectMetadata:
        raise NotImplementedError

    @abstractmethod
    def get_project(self, user_id: str, project_id: str) -> ProjectMetadata:
        raise NotImplementedError
