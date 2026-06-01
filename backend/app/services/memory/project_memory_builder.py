from datetime import UTC, datetime

from app.core.errors import ApiError
from app.core.logging import error_log, generation_log
from app.core.paths import memory_vault_root, training_root, user_projects_root
from app.models.learning import LearningBuildOutputs, LearningBuildResponse
from app.services.learning.local_training_store import LocalTrainingStore
from app.services.learning.retrieval_index_builder import RetrievalIndexBuilder
from app.services.learning.training_example_builder import TrainingExampleBuilder
from app.services.memory.obsidian_exporter import ObsidianExporter
from app.services.storage.local_project_metadata_store import LocalProjectMetadataStore


class ProjectMemoryBuilder:
    def __init__(self) -> None:
        self.project_store = LocalProjectMetadataStore()
        self.training_builder = TrainingExampleBuilder()
        self.training_store = LocalTrainingStore()
        self.retrieval_builder = RetrievalIndexBuilder()
        self.obsidian_exporter = ObsidianExporter()

    def build(
        self,
        user_id: str,
        project_id: str,
        include_obsidian: bool,
        include_global_datasets: bool,
        include_retrieval_index: bool,
    ) -> LearningBuildResponse:
        project = self.project_store.get_project(user_id, project_id)
        generation_log(user_id, project_id, "Learning memory build started.")
        try:
            example = self.training_builder.build(user_id, project_id)
            generation_log(user_id, project_id, "Training example created.")
            outputs = LearningBuildOutputs(
                training_example="memory/training_example.json",
                training_example_markdown="memory/training_example.md",
                learning_summary="memory/learning_summary.json",
                user_feedback="memory/user_feedback.json",
            )
            if include_retrieval_index:
                self.retrieval_builder.build(user_id, project_id)
                outputs.retrieval_index = "memory/retrieval_index.json"
                generation_log(user_id, project_id, "Retrieval index created.")
            if include_global_datasets:
                outputs.datasets_updated = self.training_store.export_project(example)
                generation_log(user_id, project_id, "Global training datasets updated.")
            if include_obsidian:
                outputs.obsidian_project_folder = self.obsidian_exporter.export_project(example)
                generation_log(user_id, project_id, "Obsidian vault updated.")
            self.project_store.update_project(
                user_id,
                project_id,
                {
                    "learning_memory_stale": False,
                    "revision_count": project.revision_count,
                },
            )
            return LearningBuildResponse(status="success", project_id=project_id, outputs=outputs)
        except ApiError:
            raise
        except Exception as exc:
            error_log(user_id, project_id, f"Learning memory build failed: {exc}")
            raise ApiError("LEARNING_BUILD_FAILED", "Unable to build learning memory for project.", 500) from exc

    def status(self, user_id: str, project_id: str) -> dict:
        project = self.project_store.get_project(user_id, project_id)
        project_root = user_projects_root(user_id) / project_id
        training_example = project_root / "memory" / "training_example.json"
        retrieval_index = project_root / "memory" / "retrieval_index.json"
        obsidian_summary = memory_vault_root() / "users" / user_id / "projects" / project_id / "project-summary.md"
        global_manifest = training_root() / "manifest.json"
        last_built = None
        if training_example.exists():
            last_built = datetime.fromtimestamp(training_example.stat().st_mtime, UTC).isoformat()
        return {
            "project_id": project_id,
            "has_training_example": training_example.exists(),
            "has_retrieval_index": retrieval_index.exists(),
            "has_obsidian_notes": obsidian_summary.exists(),
            "global_datasets_updated": global_manifest.exists(),
            "learning_memory_stale": project.learning_memory_stale,
            "last_built_at": str(last_built) if last_built else None,
        }
