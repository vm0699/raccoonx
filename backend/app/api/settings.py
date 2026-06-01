from fastapi import APIRouter

from app.models.settings import SettingsUpdateRequest, UserSettings
from app.services.auth.local_auth import LocalAuthProvider
from app.services.storage.local_settings_store import LocalSettingsStore

router = APIRouter(prefix="/settings", tags=["settings"])
auth_provider = LocalAuthProvider()
settings_store = LocalSettingsStore()


@router.get("/{user_id}", response_model=UserSettings)
def get_settings(user_id: str) -> UserSettings:
    auth_provider.get_local_user()
    return settings_store.get_settings(user_id)


@router.patch("/{user_id}", response_model=UserSettings)
def update_settings(user_id: str, request: SettingsUpdateRequest) -> UserSettings:
    auth_provider.get_local_user()
    return settings_store.update_settings(user_id, request)
