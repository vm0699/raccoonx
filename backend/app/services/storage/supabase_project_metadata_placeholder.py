from app.models.project import ProjectCreateRequest, ProjectMetadata, ProjectSummary
from app.services.storage.metadata_base import ProjectMetadataStore


class SupabaseProjectMetadataStore(ProjectMetadataStore):
    def list_projects(self, user_id: str) -> list[ProjectSummary]:
        raise NotImplementedError("Supabase metadata storage is not implemented in MVP1.")

    def create_project(self, request: ProjectCreateRequest) -> ProjectMetadata:
        raise NotImplementedError("Supabase metadata storage is not implemented in MVP1.")

    def get_project(self, user_id: str, project_id: str) -> ProjectMetadata:
        raise NotImplementedError("Supabase metadata storage is not implemented in MVP1.")
