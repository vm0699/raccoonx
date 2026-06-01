from pathlib import Path
from typing import Any


class QualityClassifier:
    def classify(self, project: dict[str, Any], project_root: Path) -> dict[str, Any]:
        cad = project.get("cad", {})
        errors_text = self._read_text(project_root / "logs" / "errors.log")
        has_step = bool(cad.get("has_step")) or (project_root / "cad" / "model.step").exists()
        has_stl = bool(cad.get("has_stl")) or (project_root / "cad" / "model.stl").exists()
        has_script = bool(cad.get("has_script")) or (project_root / "cad" / "script.py").exists()
        has_plan = bool(cad.get("has_plan")) or (project_root / "cad" / "plan.json").exists()
        exports_generated = has_step and has_stl
        failed = bool(errors_text.strip()) and not exports_generated
        status = "success" if exports_generated else "failed" if failed else "partial"
        return {
            "generation_status": status,
            "cad_plan_valid": has_plan,
            "freecad_script_generated": has_script,
            "freecad_execution_success": exports_generated,
            "exports_generated": exports_generated,
            "user_selected_option": (project_root / "prompts" / "selected_option.json").exists(),
            "user_feedback_rating": None,
            "user_feedback_notes": "",
            "failure_reason": self._safe_excerpt(errors_text) if failed else None,
        }

    def _read_text(self, path: Path) -> str:
        if not path.exists():
            return ""
        return path.read_text(encoding="utf-8")

    def _safe_excerpt(self, text: str) -> str:
        return text.strip()[:700] if text.strip() else ""
