from pathlib import Path

from app.core.config import settings
from app.core.errors import ApiError

ALLOWED_EXTENSIONS = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
}


class ImageValidator:
    def validate(self, filename: str, content_type: str | None, data: bytes) -> tuple[str, str]:
        suffix = Path(filename or "").suffix.lower()
        if suffix not in ALLOWED_EXTENSIONS:
            raise ApiError("INVALID_IMAGE_TYPE", "Unsupported image type. Use PNG, JPG, JPEG, or WEBP.", 400)
        expected_mime = ALLOWED_EXTENSIONS[suffix]
        if content_type and content_type not in set(ALLOWED_EXTENSIONS.values()):
            raise ApiError("INVALID_IMAGE_TYPE", "Unsupported image MIME type.", 400)
        if len(data) > settings.max_image_upload_bytes:
            raise ApiError("IMAGE_TOO_LARGE", "Image exceeds the 10 MB upload limit.", 400)
        if len(data) == 0:
            raise ApiError("IMAGE_UPLOAD_FAILED", "Uploaded image is empty.", 400)
        return suffix, content_type or expected_mime
