from app.core.paths import app_data_dir, training_root
from app.models.diagnostics import DiagnosticCheck


class StorageChecker:
    def app_data(self) -> DiagnosticCheck:
        root = app_data_dir()
        try:
            root.mkdir(parents=True, exist_ok=True)
            probe = root / ".write-check"
            probe.write_text("ok", encoding="utf-8")
            probe.unlink(missing_ok=True)
            writable = True
        except OSError:
            writable = False
        return DiagnosticCheck(
            status="ok" if writable else "error",
            message="app-data is writable." if writable else "app-data is not writable.",
            details={"path": str(root), "writable": writable},
        )

    def storage_mode(self) -> DiagnosticCheck:
        return DiagnosticCheck(
            status="ok",
            message="Local filesystem storage is active.",
            details={"mode": "local", "metadata_store": "local_json", "file_store": "local_filesystem"},
        )

    def learning(self) -> DiagnosticCheck:
        manifest = training_root() / "manifest.json"
        exists = manifest.exists()
        return DiagnosticCheck(
            status="ok" if exists else "warning",
            message="Learning manifest exists." if exists else "Learning manifest has not been created yet.",
            details={"manifest_exists": exists, "path": str(manifest)},
        )
