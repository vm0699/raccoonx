from pathlib import Path


class ProjectFileAuditor:
    required_folders = ["prompts", "cad", "exports", "revisions", "memory", "logs"]
    safe_placeholder_files = [
        "logs/generation.log",
        "logs/errors.log",
        "memory/design_notes.md",
    ]

    def missing_folders(self, project_root: Path) -> list[str]:
        return [folder for folder in self.required_folders if not (project_root / folder).is_dir()]

    def missing_safe_placeholders(self, project_root: Path) -> list[str]:
        return [path for path in self.safe_placeholder_files if not (project_root / path).exists()]
