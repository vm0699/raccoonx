from app.models.diagnostics import DiagnosticCheck


class BackendHealthChecker:
    def check(self) -> DiagnosticCheck:
        return DiagnosticCheck(status="ok", message="Backend is running.")
