import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from app.core.paths import training_root
from app.services.learning.training_example_builder import write_json


DATASET_FILES = {
    "cad_plan_dataset": "cad_plan_dataset.jsonl",
    "clarification_dataset": "clarification_dataset.jsonl",
    "design_options_dataset": "design_options_dataset.jsonl",
    "image_to_prompt_dataset": "image_to_prompt_dataset.jsonl",
    "freecad_success_dataset": "freecad_success_dataset.jsonl",
    "freecad_failures_dataset": "freecad_failures_dataset.jsonl",
    "project_summary_dataset": "project_summary_dataset.jsonl",
}


class DatasetManifest:
    def ensure_training_files(self) -> None:
        root = training_root()
        root.mkdir(parents=True, exist_ok=True)
        for filename in DATASET_FILES.values():
            (root / filename).touch(exist_ok=True)
        retrieval_manifest = root / "retrieval_manifest.json"
        if not retrieval_manifest.exists():
            write_json(retrieval_manifest, {"schema_version": "1.0", "project_indexes": []})

    def update(self) -> dict[str, Any]:
        self.ensure_training_files()
        root = training_root()
        now = datetime.now(UTC).isoformat()
        datasets = {}
        for key, filename in DATASET_FILES.items():
            path = root / filename
            datasets[key] = {
                "path": f"training/{filename}",
                "count": self._count_jsonl(path),
                "last_updated": now,
            }
        manifest = {
            "schema_version": "1.0",
            "created_at": self._existing_created_at(root / "manifest.json") or now,
            "updated_at": now,
            "datasets": datasets,
            "export_policy": {
                "local_only": True,
                "cloud_ready": True,
                "contains_user_prompts": True,
                "contains_file_paths": True,
                "contains_binary_files": False,
            },
            "future_cloud_mapping": {
                "metadata_database": "MongoDB/Supabase/Postgres",
                "object_storage": "S3/Supabase Storage",
                "vector_database": "MongoDB Atlas Vector Search/Qdrant/Chroma/LanceDB",
            },
        }
        write_json(root / "manifest.json", manifest)
        return manifest

    def read(self) -> dict[str, Any]:
        manifest_path = training_root() / "manifest.json"
        if not manifest_path.exists():
            return self.update()
        return json.loads(manifest_path.read_text(encoding="utf-8"))

    def _count_jsonl(self, path: Path) -> int:
        if not path.exists():
            return 0
        return sum(1 for line in path.read_text(encoding="utf-8").splitlines() if line.strip())

    def _existing_created_at(self, path: Path) -> str | None:
        if not path.exists():
            return None
        try:
            return json.loads(path.read_text(encoding="utf-8")).get("created_at")
        except json.JSONDecodeError:
            return None
