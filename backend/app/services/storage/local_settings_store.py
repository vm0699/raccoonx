from app.core.paths import user_root
from app.models.settings import SettingsUpdateRequest, UserSettings
from app.services.storage.local_project_metadata_store import read_json, write_json


class LocalSettingsStore:
    def ensure_settings(self, user_id: str) -> UserSettings:
        settings_path = user_root(user_id) / "settings.json"
        if settings_path.exists():
            return UserSettings(**read_json(settings_path))

        settings = UserSettings()
        write_json(settings_path, settings.model_dump())
        return settings

    def get_settings(self, user_id: str) -> UserSettings:
        return self.ensure_settings(user_id)

    def update_settings(self, user_id: str, update: SettingsUpdateRequest) -> UserSettings:
        return self.update_settings_object(user_id, update.model_dump(exclude_unset=True))

    def update_settings_object(self, user_id: str, update_data: dict) -> UserSettings:
        settings = self.ensure_settings(user_id)
        data = settings.model_dump()
        for key, value in update_data.items():
            if value is not None:
                data[key] = value
        updated = UserSettings(**data)
        write_json(user_root(user_id) / "settings.json", updated.model_dump())
        return updated
