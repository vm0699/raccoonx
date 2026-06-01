from app.models.diagnostics import AppDiagnosticsResponse, DiagnosticCheck
from app.services.diagnostics.backend_health_checker import BackendHealthChecker
from app.services.diagnostics.freecad_checker import FreeCadChecker
from app.services.diagnostics.openai_checker import OpenAiChecker
from app.services.diagnostics.storage_checker import StorageChecker


class EnvironmentChecker:
    def check(self, user_id: str) -> AppDiagnosticsResponse:
        storage = StorageChecker()
        checks: dict[str, DiagnosticCheck] = {
            "backend": BackendHealthChecker().check(),
            "app_data": storage.app_data(),
            "openai": OpenAiChecker().check(),
            "freecad": FreeCadChecker().check(user_id),
            "storage": storage.storage_mode(),
            "learning": storage.learning(),
        }
        actions = [
            check.message
            for check in checks.values()
            if check.status in {"warning", "error"}
        ]
        status = "error" if any(check.status == "error" for check in checks.values()) else "warning" if actions else "ok"
        return AppDiagnosticsResponse(status=status, checks=checks, recommended_actions=actions)
