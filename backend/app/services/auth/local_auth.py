from datetime import UTC, datetime

from app.core.paths import user_projects_root, user_root
from app.models.auth import UserProfile
from app.services.auth.base import AuthProvider
from app.services.storage.local_settings_store import LocalSettingsStore
from app.services.storage.local_project_metadata_store import read_json, write_json

LOCAL_USER_ID = "local-test-user"


def iso_now() -> str:
    return datetime.now(UTC).isoformat()


class LocalAuthProvider(AuthProvider):
    def __init__(self) -> None:
        self.settings_store = LocalSettingsStore()

    def local_login(self, display_name: str) -> UserProfile:
        return self._ensure_user(display_name=display_name or "Local Test User")

    def get_local_user(self) -> UserProfile:
        return self._ensure_user(display_name="Local Test User")

    def _ensure_user(self, display_name: str) -> UserProfile:
        root = user_root(LOCAL_USER_ID)
        root.mkdir(parents=True, exist_ok=True)
        user_projects_root(LOCAL_USER_ID).mkdir(parents=True, exist_ok=True)

        profile_path = root / "profile.json"
        now = iso_now()
        if profile_path.exists():
            profile_data = read_json(profile_path)
            profile_data["display_name"] = profile_data.get("display_name") or display_name
            profile_data["updated_at"] = now
        else:
            profile_data = {
                "id": LOCAL_USER_ID,
                "display_name": display_name,
                "auth_provider": "local",
                "email": None,
                "created_at": now,
                "updated_at": now,
            }

        write_json(profile_path, profile_data)
        self.settings_store.ensure_settings(LOCAL_USER_ID)
        return UserProfile(**profile_data)
