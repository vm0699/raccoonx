import shutil
from datetime import UTC, datetime
from pathlib import Path

from app.core.errors import ApiError
from app.core.paths import app_data_dir, learning_bundles_root, memory_vault_root, training_root
from app.services.learning.training_example_builder import write_text
from app.services.memory.markdown_templates import CLOUD_MIGRATION_NOTES


class ExportBundleBuilder:
    def build(
        self,
        user_id: str,
        include_obsidian: bool,
        include_jsonl: bool,
        include_project_memory: bool,
    ) -> str:
        try:
            timestamp = datetime.now(UTC).strftime("%Y%m%d%H%M%S")
            bundle_root = learning_bundles_root() / f"raccoonx-learning-bundle-{timestamp}"
            bundle_root.mkdir(parents=True, exist_ok=True)
            if include_jsonl and training_root().exists():
                shutil.copytree(training_root(), bundle_root / "training", dirs_exist_ok=True)
            if include_obsidian and memory_vault_root().exists():
                shutil.copytree(memory_vault_root(), bundle_root / "memory-vault", dirs_exist_ok=True)
            if include_project_memory:
                source = app_data_dir() / "users" / user_id / "projects"
                if source.exists():
                    target = bundle_root / "project-memory" / user_id
                    for memory_path in source.glob("*/memory"):
                        project_id = memory_path.parent.name
                        shutil.copytree(memory_path, target / project_id / "memory", dirs_exist_ok=True)
            write_text(bundle_root / "cloud_migration_notes.md", CLOUD_MIGRATION_NOTES)
            write_text(
                bundle_root / "manifest.json",
                "{\n"
                '  "schema_version": "1.0",\n'
                f'  "user_id": "{user_id}",\n'
                f'  "created_at": "{datetime.now(UTC).isoformat()}"\n'
                "}\n",
            )
            return str(bundle_root.relative_to(app_data_dir()))
        except Exception as exc:
            raise ApiError("EXPORT_BUNDLE_FAILED", "Unable to create local learning bundle.", 500) from exc
