import json
from pathlib import Path
from typing import Any

from app.core.errors import ApiError
from app.core.paths import training_root
from app.models.training_example import TrainingExample
from app.services.learning.dataset_manifest import DATASET_FILES, DatasetManifest


class LocalTrainingStore:
    def __init__(self) -> None:
        self.manifest = DatasetManifest()

    def export_project(self, example: TrainingExample) -> list[str]:
        self.manifest.ensure_training_files()
        updated: list[str] = []
        rows = self._dataset_rows(example)
        for dataset_name, row in rows.items():
            if row is None:
                continue
            self._upsert_jsonl(training_root() / DATASET_FILES[dataset_name], row)
            updated.append(dataset_name)
        self.manifest.update()
        return updated

    def _dataset_rows(self, example: TrainingExample) -> dict[str, dict[str, Any] | None]:
        prompt = example.input.get("original_prompt", "")
        qna = example.input.get("clarification_qna", [])
        cad_plan = example.output.get("cad_plan", {})
        design_options = example.output.get("design_options", [])
        selected_option = example.output.get("selected_option", {})
        image_prompt = example.input.get("image_to_prompt", {})
        quality = example.quality
        status = quality.get("generation_status")
        return {
            "cad_plan_dataset": self._row(
                "cad_plan_generation",
                example,
                {
                    "input": {
                        "prompt": prompt,
                        "clarification_qna": qna,
                        "selected_option": selected_option,
                    },
                    "output": {"cad_plan": cad_plan},
                    "quality": {
                        "success": status == "success",
                        "validated": bool(quality.get("cad_plan_valid")),
                        "freecad_success": bool(quality.get("freecad_execution_success")),
                    },
                },
            )
            if cad_plan
            else None,
            "clarification_dataset": self._row(
                "clarification_generation",
                example,
                {
                    "input": {"prompt": prompt},
                    "output": {"questions": qna},
                    "answers": qna,
                },
            )
            if qna
            else None,
            "design_options_dataset": self._row(
                "design_option_generation",
                example,
                {
                    "input": {"prompt": prompt, "clarification_qna": qna},
                    "output": {"design_options": design_options},
                    "selected_option_id": selected_option.get("id") if isinstance(selected_option, dict) else None,
                },
            )
            if design_options
            else None,
            "image_to_prompt_dataset": self._row(
                "image_to_prompt",
                example,
                {
                    "input": {
                        "image_path": image_prompt.get("source_image_path") if isinstance(image_prompt, dict) else None,
                        "image_metadata": {},
                    },
                    "output": {
                        "generated_prompt": image_prompt.get("generated_prompt") if isinstance(image_prompt, dict) else "",
                        "observed_features": image_prompt.get("observed_features", []) if isinstance(image_prompt, dict) else [],
                        "missing_information": image_prompt.get("missing_information", []) if isinstance(image_prompt, dict) else [],
                        "warnings": image_prompt.get("warnings", []) if isinstance(image_prompt, dict) else [],
                    },
                },
            )
            if isinstance(image_prompt, dict) and image_prompt.get("generated_prompt")
            else None,
            "freecad_success_dataset": self._row(
                "freecad_generation_success",
                example,
                {
                    "object_type": cad_plan.get("object_type") if isinstance(cad_plan, dict) else None,
                    "cad_plan": cad_plan,
                    "script_path": example.output.get("freecad_script_path"),
                    "exports": example.output.get("exports", {}),
                },
            )
            if status == "success"
            else None,
            "freecad_failures_dataset": self._row(
                "freecad_generation_failure",
                example,
                {
                    "cad_plan": cad_plan,
                    "error_summary": quality.get("failure_reason"),
                    "stderr_excerpt": quality.get("failure_reason"),
                    "failure_stage": "freecad_execution",
                },
            )
            if status == "failed"
            else None,
            "project_summary_dataset": self._row(
                "project_summary",
                example,
                {
                    "project_name": example.project_name,
                    "current_phase": self._current_phase(example),
                    "status": status,
                    "tags": example.learning_tags,
                },
            ),
        }

    def _row(
        self,
        task: str,
        example: TrainingExample,
        payload: dict[str, Any],
    ) -> dict[str, Any]:
        return {
            "id": f"{task}_{example.user_id}_{example.project_id}",
            "schema_version": "1.0",
            "task": task,
            "project_id": example.project_id,
            "user_id": example.user_id,
            **payload,
        }

    def _current_phase(self, example: TrainingExample) -> str:
        if example.quality.get("generation_status") == "success":
            return "cad_generated"
        if example.output.get("cad_plan"):
            return "cad_plan_generated"
        if example.output.get("design_options"):
            return "design_options_generated"
        return "partial"

    def _upsert_jsonl(self, path: Path, row: dict[str, Any]) -> None:
        try:
            rows: list[dict[str, Any]] = []
            if path.exists():
                for line in path.read_text(encoding="utf-8").splitlines():
                    if line.strip():
                        rows.append(json.loads(line))
            rows = [existing for existing in rows if existing.get("id") != row["id"]]
            rows.append(row)
            tmp_path = path.with_suffix(path.suffix + ".tmp")
            tmp_path.write_text(
                "".join(json.dumps(item, ensure_ascii=False) + "\n" for item in rows),
                encoding="utf-8",
            )
            tmp_path.replace(path)
        except Exception as exc:
            raise ApiError(
                "TRAINING_DATASET_WRITE_FAILED",
                "Unable to write local training dataset.",
                500,
                {"path": str(path)},
            ) from exc
