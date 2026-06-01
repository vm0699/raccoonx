from pathlib import Path

from app.services.storage.file_base import ProjectFileStore


class SupabaseProjectFileStore(ProjectFileStore):
    def create_project_files(self, user_id: str, project_id: str) -> Path:
        raise NotImplementedError("Supabase file storage is not implemented in MVP1.")
