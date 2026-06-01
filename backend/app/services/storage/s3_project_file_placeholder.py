from pathlib import Path

from app.services.storage.file_base import ProjectFileStore


class S3ProjectFileStore(ProjectFileStore):
    def create_project_files(self, user_id: str, project_id: str) -> Path:
        raise NotImplementedError("S3 file storage is not implemented in MVP1.")
