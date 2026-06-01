import os
from dataclasses import dataclass
from pathlib import Path

try:
    from dotenv import load_dotenv
except ImportError:  # pragma: no cover - dependency is declared in requirements.
    load_dotenv = None

if load_dotenv:
    load_dotenv(Path(__file__).resolve().parents[3] / ".env")


@dataclass(frozen=True)
class Settings:
    app_name: str = os.getenv("RACCOONX_APP_NAME", "raccoonX")
    app_version: str = os.getenv("RACCOONX_APP_VERSION", "0.1.0")
    environment: str = os.getenv("RACCOONX_ENV", "development")
    app_data_dir: str = os.getenv("RACCOONX_APP_DATA_DIR", "./app-data")
    backend_port: int = int(os.getenv("RACCOONX_BACKEND_PORT", "8000"))
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    openai_model: str = os.getenv("RACCOONX_OPENAI_MODEL", "gpt-4o-mini")
    max_image_upload_bytes: int = int(os.getenv("RACCOONX_MAX_IMAGE_UPLOAD_BYTES", "10485760"))


settings = Settings()
