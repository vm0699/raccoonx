from datetime import UTC, datetime

from app.core.paths import user_projects_root
from app.models.sketch import SketchUploadInfo


class ImageStore:
    def save(self, user_id: str, project_id: str, suffix: str, mime_type: str, data: bytes) -> SketchUploadInfo:
        folder = user_projects_root(user_id) / project_id / "uploads" / "sketches"
        folder.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now(UTC).strftime("%Y%m%d_%H%M%S_%f")
        filename = f"sketch_{stamp}{suffix}"
        path = folder / filename
        path.write_bytes(data)
        return SketchUploadInfo(
            relative_path=f"uploads/sketches/{filename}",
            mime_type=mime_type,
            size_bytes=len(data),
        )
