import subprocess
from pathlib import Path

from app.core.errors import ApiError
from app.core.logging import error_log, generation_log
from app.models.export import ExportItemStatus, ExportStatus
from app.services.cad.cad_artifact_store import CadArtifactStore
from app.services.cad.freecad_detector import FreeCadDetector
from app.services.storage.local_project_metadata_store import LocalProjectMetadataStore, iso_now


class FreeCadRunner:
    def __init__(self) -> None:
        self.artifacts = CadArtifactStore()
        self.detector = FreeCadDetector()
        self.project_store = LocalProjectMetadataStore()

    def run(self, user_id: str, project_id: str, export_formats: list[str]) -> ExportStatus:
        self.project_store.get_project(user_id, project_id)
        status = self.detector.status(user_id)
        if not status.available or not status.path:
            error_log(user_id, project_id, "FreeCAD executable was not found.")
            raise ApiError(
                "FREECAD_NOT_CONFIGURED",
                "FreeCAD executable was not found. Configure FreeCAD path in settings.",
                400,
            )

        script_path = self.artifacts.script_path(user_id, project_id)
        if not script_path.exists():
            raise ApiError("FREECAD_SCRIPT_NOT_FOUND", "FreeCAD script has not been generated.", 404)

        generation_log(user_id, project_id, "FreeCAD execution started.")
        result = subprocess.run(
            [status.path, str(script_path)],
            cwd=str(script_path.parent),
            capture_output=True,
            text=True,
            timeout=180,
        )
        if result.stdout:
            generation_log(user_id, project_id, result.stdout.strip())
        if result.stderr:
            error_log(user_id, project_id, result.stderr.strip())
        if result.returncode != 0:
            raise ApiError(
                "FREECAD_EXECUTION_FAILED",
                "FreeCAD failed to generate the model.",
                500,
                {"stderr": result.stderr[-4000:]},
            )

        outputs = self._outputs(user_id, project_id)
        project = self.project_store.get_project(user_id, project_id)
        cad = project.cad.model_dump()
        cad["has_step"] = outputs.step.available
        cad["has_stl"] = outputs.stl.available
        cad["has_script"] = True
        self.project_store.update_project(
            user_id,
            project_id,
            {
                "current_phase": "cad_generated",
                "updated_at": iso_now(),
                "cad": cad,
            },
        )
        generation_log(
            user_id,
            project_id,
            f"FreeCAD execution completed. STEP={outputs.step.available} STL={outputs.stl.available}",
        )
        if "STEP" in export_formats and not outputs.step.available:
            raise ApiError("EXPORT_FILE_MISSING", "STEP export file was not created.", 500)
        if "STL" in export_formats and not outputs.stl.available:
            raise ApiError("EXPORT_FILE_MISSING", "STL export file was not created.", 500)
        return outputs

    def _outputs(self, user_id: str, project_id: str) -> ExportStatus:
        return ExportStatus(
            fcstd=self._item(self.artifacts.fcstd_path(user_id, project_id), "cad/model.FCStd"),
            step=self._item(self.artifacts.step_path(user_id, project_id), "cad/model.step"),
            stl=self._item(self.artifacts.stl_path(user_id, project_id), "cad/model.stl"),
        )

    def _item(self, path: Path, relative_path: str) -> ExportItemStatus:
        return ExportItemStatus(
            available=path.exists() and path.stat().st_size > 0,
            path=relative_path if path.exists() else None,
        )
