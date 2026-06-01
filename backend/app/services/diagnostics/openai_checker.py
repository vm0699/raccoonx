from app.core.config import settings
from app.models.diagnostics import DiagnosticCheck


class OpenAiChecker:
    def check(self) -> DiagnosticCheck:
        configured = bool(settings.openai_api_key)
        return DiagnosticCheck(
            status="ok" if configured else "warning",
            message="OpenAI API key configured." if configured else "OpenAI API key is not configured.",
            details={"configured": configured},
        )
