from app.models.diagnostics import DiagnosticCheck
from app.services.cad.freecad_detector import FreeCadDetector


class FreeCadChecker:
    def check(self, user_id: str) -> DiagnosticCheck:
        status = FreeCadDetector().status(user_id)
        return DiagnosticCheck(
            status="ok" if status.available else "warning",
            message=status.message,
            details=status.model_dump(),
        )
