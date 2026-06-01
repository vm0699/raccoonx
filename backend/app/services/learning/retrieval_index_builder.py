import json
from pathlib import Path
from typing import Any

from app.core.paths import training_root, user_projects_root
from app.services.learning.training_example_builder import read_optional_json, read_optional_text, write_json


class RetrievalIndexBuilder:
    def build(self, user_id: str, project_id: str) -> dict[str, Any]:
        project_root = user_projects_root(user_id) / project_id
        cad_plan = read_optional_json(project_root / "cad" / "plan.json", {})
        selected_option = read_optional_json(project_root / "prompts" / "selected_option.json", {})
        docs = [
            self._doc(
                "doc_prompt",
                "prompt",
                read_optional_text(project_root / "prompts" / "original_prompt.md"),
                ["prompt"],
                "prompts/original_prompt.md",
            ),
            self._doc(
                "doc_image_prompt",
                "image_to_prompt",
                read_optional_text(project_root / "prompts" / "image_to_prompt.md"),
                ["image_to_prompt"],
                "prompts/image_to_prompt.md",
            ),
            self._doc(
                "doc_selected_option",
                "selected_option",
                json.dumps(selected_option, indent=2) if selected_option else "",
                ["selected_option"],
                "prompts/selected_option.json",
            ),
            self._doc(
                "doc_cad_plan",
                "cad_plan",
                self._cad_plan_text(cad_plan),
                ["cad_plan", *self._feature_tags(cad_plan)],
                "cad/plan.json",
            ),
        ]
        index = {
            "schema_version": "1.0",
            "project_id": project_id,
            "documents": [doc for doc in docs if doc["text"].strip()],
            "future_embedding_ready": True,
            "embedding_model": None,
            "vector_ids": [],
        }
        write_json(project_root / "memory" / "retrieval_index.json", index)
        self._update_manifest(user_id, project_id)
        return index

    def _doc(
        self,
        doc_id: str,
        doc_type: str,
        text: str,
        tags: list[str],
        source_path: str,
    ) -> dict[str, Any]:
        return {
            "id": doc_id,
            "type": doc_type,
            "text": text,
            "tags": tags,
            "source_path": source_path,
        }

    def _cad_plan_text(self, cad_plan: dict[str, Any]) -> str:
        if not cad_plan:
            return ""
        feature_types = ", ".join(self._feature_tags(cad_plan))
        return (
            f"{cad_plan.get('project_name', 'CAD project')} "
            f"object_type={cad_plan.get('object_type', 'unknown')} "
            f"features={feature_types} "
            f"description={cad_plan.get('description', '')}"
        )

    def _feature_tags(self, cad_plan: dict[str, Any]) -> list[str]:
        return [
            str(feature.get("type"))
            for feature in cad_plan.get("features", [])
            if isinstance(feature, dict) and feature.get("type")
        ]

    def _update_manifest(self, user_id: str, project_id: str) -> None:
        manifest_path = training_root() / "retrieval_manifest.json"
        manifest = read_optional_json(
            manifest_path,
            {"schema_version": "1.0", "project_indexes": []},
        )
        entry = {
            "user_id": user_id,
            "project_id": project_id,
            "path": f"users/{user_id}/projects/{project_id}/memory/retrieval_index.json",
        }
        rows = [
            row
            for row in manifest.get("project_indexes", [])
            if row.get("project_id") != project_id or row.get("user_id") != user_id
        ]
        rows.append(entry)
        manifest["project_indexes"] = rows
        write_json(manifest_path, manifest)
