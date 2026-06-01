import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from app.core.paths import user_projects_root
from app.models.training_example import TrainingExample
from app.services.learning.quality_classifier import QualityClassifier


def iso_now() -> str:
    return datetime.now(UTC).isoformat()


def read_optional_json(path: Path, default: Any) -> Any:
    if not path.exists() or path.stat().st_size == 0:
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return default


def read_optional_text(path: Path) -> str:
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8")


def write_json(path: Path, data: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_suffix(path.suffix + ".tmp")
    tmp_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    tmp_path.replace(path)


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp_path = path.with_suffix(path.suffix + ".tmp")
    tmp_path.write_text(text, encoding="utf-8")
    tmp_path.replace(path)


class TrainingExampleBuilder:
    def __init__(self) -> None:
        self.quality_classifier = QualityClassifier()

    def build(self, user_id: str, project_id: str) -> TrainingExample:
        project_root = user_projects_root(user_id) / project_id
        project = read_optional_json(project_root / "project.json", {})
        prompt_session = read_optional_json(project_root / "prompts" / "prompt_session.json", {})
        clarification = read_optional_json(project_root / "prompts" / "clarification_qa.json", {})
        image_prompt = read_optional_json(project_root / "prompts" / "image_to_prompt_session.json", {})
        design_options = read_optional_json(project_root / "prompts" / "design_options.json", {})
        selected_option = read_optional_json(project_root / "prompts" / "selected_option.json", {})
        cad_plan = read_optional_json(project_root / "cad" / "plan.json", {})
        exports = self._exports(project_root)
        quality = self.quality_classifier.classify(project, project_root)
        tags = self._learning_tags(project, selected_option, cad_plan)
        now = iso_now()
        created_at = project.get("created_at") or now
        updated_at = project.get("updated_at") or now

        clarification_qna = self._clarification_qna(clarification)
        example = TrainingExample(
            schema_version="1.0",
            example_id=f"tex_{project_id}_{updated_at.replace(':', '').replace('.', '')}",
            user_id=user_id,
            project_id=project_id,
            project_name=project.get("name", "Untitled CAD Project"),
            created_at=created_at,
            updated_at=updated_at,
            task_type="cad_generation",
            input={
                "source": project.get("source", "unknown"),
                "original_prompt": read_optional_text(project_root / "prompts" / "original_prompt.md"),
                "image_to_prompt": image_prompt.get("image_prompt", image_prompt),
                "clarification_qna": clarification_qna,
                "selected_design_option": selected_option.get("selected_option", selected_option),
            },
            output={
                "design_options": design_options.get("options", design_options if isinstance(design_options, list) else []),
                "selected_option": selected_option.get("selected_option", selected_option),
                "cad_plan": cad_plan,
                "freecad_script_path": "cad/script.py" if (project_root / "cad" / "script.py").exists() else None,
                "exports": exports,
            },
            quality=quality,
            learning_tags=tags,
            file_refs={
                "project_json": "project.json",
                "prompt_session": "prompts/prompt_session.json",
                "clarification": "prompts/clarification_qa.json",
                "design_options": "prompts/design_options.json",
                "selected_option": "prompts/selected_option.json",
                "cad_plan": "cad/plan.json",
                "script": "cad/script.py",
                "generation_log": "logs/generation.log",
                "error_log": "logs/errors.log",
            },
        )
        self.write_project_memory(project_root, example)
        return example

    def write_project_memory(self, project_root: Path, example: TrainingExample) -> None:
        memory_root = project_root / "memory"
        write_json(memory_root / "training_example.json", example.model_dump())
        write_text(memory_root / "training_example.md", self._example_markdown(example))
        write_json(
            memory_root / "learning_summary.json",
            {
                "schema_version": "1.0",
                "project_id": example.project_id,
                "status": example.quality.get("generation_status"),
                "tags": example.learning_tags,
                "updated_at": iso_now(),
                "training_example": "memory/training_example.json",
            },
        )
        feedback_path = memory_root / "user_feedback.json"
        if not feedback_path.exists():
            write_json(
                feedback_path,
                {
                    "rating": None,
                    "notes": "",
                    "accepted_for_training": True,
                    "updated_at": iso_now(),
                },
            )
        design_notes = memory_root / "design_notes.md"
        if not design_notes.exists():
            write_text(design_notes, "# Design Notes\n\n")

    def _clarification_qna(self, data: Any) -> list[dict[str, Any]]:
        payload = data.get("questions", data) if isinstance(data, dict) else data
        questions = payload if isinstance(payload, list) else []
        answers = data.get("answers", []) if isinstance(data, dict) else []
        answer_by_id = {
            item.get("question_id"): item.get("answer")
            for item in answers
            if isinstance(item, dict)
        }
        qna: list[dict[str, Any]] = []
        for question in questions:
            if not isinstance(question, dict):
                continue
            qna.append(
                {
                    "question_id": question.get("id"),
                    "question": question.get("question"),
                    "answer": question.get("answer") or answer_by_id.get(question.get("id")) or "",
                }
            )
        return qna

    def _exports(self, project_root: Path) -> dict[str, dict[str, Any]]:
        cad_root = project_root / "cad"
        return {
            "fcstd": self._export_item(cad_root / "model.FCStd", "cad/model.FCStd"),
            "step": self._export_item(cad_root / "model.step", "cad/model.step"),
            "stl": self._export_item(cad_root / "model.stl", "cad/model.stl"),
        }

    def _export_item(self, path: Path, relative_path: str) -> dict[str, Any]:
        return {
            "available": path.exists() and path.stat().st_size > 0,
            "path": relative_path if path.exists() else None,
        }

    def _learning_tags(
        self,
        project: dict[str, Any],
        selected_option: Any,
        cad_plan: dict[str, Any],
    ) -> list[str]:
        tags: set[str] = {"raccoonx", "cad"}
        source = project.get("source")
        if source:
            tags.add(str(source))
        object_type = cad_plan.get("object_type")
        if object_type:
            tags.add(str(object_type))
        option = selected_option.get("selected_option", selected_option) if isinstance(selected_option, dict) else {}
        cad_intent = option.get("cad_intent", {}) if isinstance(option, dict) else {}
        if cad_intent.get("manufacturing_method"):
            tags.add(str(cad_intent["manufacturing_method"]))
        for feature in cad_plan.get("features", []):
            if isinstance(feature, dict) and feature.get("type"):
                tags.add(str(feature["type"]))
        return sorted(tags)

    def _example_markdown(self, example: TrainingExample) -> str:
        prompt = example.input.get("original_prompt") or "(No prompt saved.)"
        status = example.quality.get("generation_status", "partial")
        return (
            "---\n"
            "type: raccoonx_training_example\n"
            'schema_version: "1.0"\n'
            f"user_id: {example.user_id}\n"
            f"project_id: {example.project_id}\n"
            f"status: {status}\n"
            "---\n\n"
            f"# Training Example: {example.project_name}\n\n"
            f"- Status: {status}\n"
            f"- Tags: {', '.join(example.learning_tags)}\n\n"
            "## Prompt\n\n"
            f"{prompt}\n\n"
            "## Quality\n\n"
            f"```json\n{json.dumps(example.quality, indent=2)}\n```\n"
        )
