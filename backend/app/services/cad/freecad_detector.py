import shutil
from pathlib import Path

from app.models.freecad import FreeCadStatusResponse
from app.services.cad.freecad_paths import (
    LINUX_FREECAD_CANDIDATES,
    MACOS_FREECAD_CANDIDATES,
    WINDOWS_FREECAD_CANDIDATES,
)
from app.services.storage.local_settings_store import LocalSettingsStore


class FreeCadDetector:
    def __init__(self) -> None:
        self.settings_store = LocalSettingsStore()

    def status(self, user_id: str) -> FreeCadStatusResponse:
        settings = self.settings_store.get_settings(user_id)
        if settings.freecad_path:
            path = Path(settings.freecad_path)
            if path.exists():
                return FreeCadStatusResponse(
                    configured=True,
                    available=True,
                    path=str(path),
                    source="settings",
                    message="FreeCAD is available.",
                )
            return self._missing(configured=True)

        auto = self.detect()
        if auto:
            return FreeCadStatusResponse(
                configured=True,
                available=True,
                path=str(auto),
                source="auto_detected",
                message="FreeCAD is available.",
            )
        return self._missing(configured=False)

    def update_path(self, user_id: str, freecad_path: str) -> FreeCadStatusResponse:
        self.settings_store.update_settings_object(user_id, {"freecad_path": freecad_path})
        return self.status(user_id)

    def detect(self) -> Path | None:
        command = shutil.which("FreeCADCmd") or shutil.which("freecadcmd")
        if command:
            return Path(command)
        for path in WINDOWS_FREECAD_CANDIDATES + MACOS_FREECAD_CANDIDATES + LINUX_FREECAD_CANDIDATES:
            if path.exists():
                return path
        return None

    def _missing(self, configured: bool) -> FreeCadStatusResponse:
        return FreeCadStatusResponse(
            configured=configured,
            available=False,
            path=None,
            source=None,
            message="FreeCAD executable was not found. Configure FreeCAD path in settings.",
        )
