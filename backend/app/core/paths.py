from pathlib import Path

from app.core.config import settings


def project_root() -> Path:
    return Path(__file__).resolve().parents[3]


def app_data_dir() -> Path:
    configured = Path(settings.app_data_dir)
    if configured.is_absolute():
        return configured
    return project_root() / configured


def user_root(user_id: str) -> Path:
    return app_data_dir() / "users" / user_id


def user_projects_root(user_id: str) -> Path:
    return user_root(user_id) / "projects"


def training_root() -> Path:
    return app_data_dir() / "training"


def memory_vault_root() -> Path:
    return app_data_dir() / "memory-vault"


def learning_bundles_root() -> Path:
    return app_data_dir() / "exports" / "learning-bundles"


def project_backups_root() -> Path:
    return app_data_dir() / "backups" / "projects"


def project_bundles_root() -> Path:
    return app_data_dir() / "exports" / "project-bundles"
