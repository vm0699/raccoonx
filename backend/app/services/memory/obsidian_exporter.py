import json
from pathlib import Path

from app.core.errors import ApiError
from app.core.paths import memory_vault_root
from app.models.training_example import TrainingExample
from app.services.learning.training_example_builder import write_text
from app.services.memory.markdown_templates import code_json, frontmatter
from app.services.memory.memory_vault_store import MemoryVaultStore


class ObsidianExporter:
    def __init__(self) -> None:
        self.vault_store = MemoryVaultStore()

    def export_project(self, example: TrainingExample) -> str:
        try:
            root = self.vault_store.ensure_base()
            project_root = root / "users" / example.user_id / "projects" / example.project_id
            project_root.mkdir(parents=True, exist_ok=True)
            self._write_project_notes(project_root, example)
            self._update_indexes(example)
            return project_root.relative_to(memory_vault_root().parent).as_posix()
        except Exception as exc:
            raise ApiError("OBSIDIAN_EXPORT_FAILED", "Unable to write Obsidian vault notes.", 500) from exc

    def _write_project_notes(self, project_root: Path, example: TrainingExample) -> None:
        exports = example.output.get("exports", {})
        links = "\n".join(
            [
                "- [[prompt-and-clarification]]",
                "- [[image-to-prompt]]",
                "- [[design-options]]",
                "- [[selected-option]]",
                "- [[cad-plan]]",
                "- [[freecad-result]]",
                "- [[errors-and-fixes]]",
                "- [[training-example]]",
            ]
        )
        write_text(
            project_root / "project-summary.md",
            frontmatter("raccoonx_project_summary", example)
            + f"# {example.project_name}\n\n"
            + f"- Status: {example.quality.get('generation_status')}\n"
            + f"- Current phase: {self._phase(example)}\n"
            + f"- Source: {example.input.get('source')}\n"
            + f"- FCStd: {exports.get('fcstd', {}).get('path') or 'Not generated'}\n"
            + f"- STEP: {exports.get('step', {}).get('path') or 'Not generated'}\n"
            + f"- STL: {exports.get('stl', {}).get('path') or 'Not generated'}\n\n"
            + "## Notes\n\n"
            + f"{links}\n",
        )
        write_text(
            project_root / "prompt-and-clarification.md",
            frontmatter("raccoonx_prompt_clarification", example)
            + "# Prompt and Clarification\n\n"
            + "## Original Prompt\n\n"
            + f"{example.input.get('original_prompt') or '(No prompt saved.)'}\n\n"
            + "## Clarification Q&A\n\n"
            + self._qna_markdown(example.input.get("clarification_qna", [])),
        )
        write_text(
            project_root / "image-to-prompt.md",
            frontmatter("raccoonx_image_to_prompt", example)
            + "# Image to Prompt\n\n"
            + code_json(example.input.get("image_to_prompt", {})),
        )
        write_text(
            project_root / "design-options.md",
            frontmatter("raccoonx_design_options", example)
            + "# Design Options\n\n"
            + code_json(example.output.get("design_options", [])),
        )
        write_text(
            project_root / "selected-option.md",
            frontmatter("raccoonx_selected_option", example)
            + "# Selected Option\n\n"
            + code_json(example.output.get("selected_option", {})),
        )
        write_text(
            project_root / "cad-plan.md",
            frontmatter("raccoonx_cad_plan", example)
            + "# CAD Plan\n\n"
            + "- Plan file: `cad/plan.json`\n\n"
            + code_json(example.output.get("cad_plan", {})),
        )
        write_text(
            project_root / "freecad-result.md",
            frontmatter("raccoonx_freecad_result", example)
            + "# FreeCAD Result\n\n"
            + f"- Script: `{example.output.get('freecad_script_path') or 'Not generated'}`\n"
            + f"- Exports: `{json.dumps(exports)}`\n"
            + "- Generation log: `logs/generation.log`\n",
        )
        write_text(
            project_root / "errors-and-fixes.md",
            frontmatter("raccoonx_errors_fixes", example)
            + "# Errors and Fixes\n\n"
            + (example.quality.get("failure_reason") or "No known errors recorded for this export.\n"),
        )
        write_text(
            project_root / "training-example.md",
            frontmatter("raccoonx_training_example_note", example)
            + "# Training Example\n\n"
            + code_json(example.model_dump()),
        )

    def _update_indexes(self, example: TrainingExample) -> None:
        user_projects = [{"id": example.project_id, "name": example.project_name}]
        self.vault_store.update_user_index(example.user_id, user_projects)
        root = memory_vault_root()
        status = example.quality.get("generation_status")
        index_path = root / ("successful-generations" if status == "success" else "failed-generations") / "index.md"
        existing = index_path.read_text(encoding="utf-8") if index_path.exists() else ""
        link = f"- [[../users/{example.user_id}/projects/{example.project_id}/project-summary|{example.project_name}]]"
        if link not in existing:
            write_text(index_path, existing.rstrip() + "\n" + link + "\n")

    def _phase(self, example: TrainingExample) -> str:
        if example.quality.get("generation_status") == "success":
            return "cad_generated"
        if example.output.get("cad_plan"):
            return "cad_plan_generated"
        return "partial"

    def _qna_markdown(self, qna: list[dict]) -> str:
        if not qna:
            return "(No clarification Q&A saved.)\n"
        return "\n".join(
            f"### {item.get('question_id')}\n\n{item.get('question')}\n\n**Answer:** {item.get('answer') or ''}\n"
            for item in qna
        )
