from pydantic import BaseModel


class ProjectBackupRequest(BaseModel):
    user_id: str
    include_cad_files: bool = True
    include_learning_memory: bool = True
    include_logs: bool = True


class ProjectBackupResponse(BaseModel):
    status: str
    backup_path: str
    manifest_path: str


class ProjectExportBundleRequest(BaseModel):
    user_id: str
    include_cad_files: bool = True
    include_obsidian_notes: bool = True
    include_training_example: bool = True


class ProjectExportBundleResponse(BaseModel):
    status: str
    bundle_path: str
