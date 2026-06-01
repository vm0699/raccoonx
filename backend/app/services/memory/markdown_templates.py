import json
from typing import Any

from app.models.training_example import TrainingExample


def frontmatter(note_type: str, example: TrainingExample, extra_tags: list[str] | None = None) -> str:
    tags = ["raccoonx", "cad", *(extra_tags or example.learning_tags)]
    tag_lines = "\n".join(f"  - {tag}" for tag in sorted(set(tags)))
    return (
        "---\n"
        f"type: {note_type}\n"
        'schema_version: "1.0"\n'
        f"user_id: {example.user_id}\n"
        f"project_id: {example.project_id}\n"
        f"project_name: {example.project_name}\n"
        f"status: {example.quality.get('generation_status')}\n"
        "tags:\n"
        f"{tag_lines}\n"
        f"created_at: {example.created_at}\n"
        f"updated_at: {example.updated_at}\n"
        "---\n\n"
    )


def code_json(value: Any) -> str:
    return f"```json\n{json.dumps(value, indent=2)}\n```\n"


CLOUD_MIGRATION_NOTES = """# raccoonX Cloud Migration Notes

This folder is local-only in MVP1. It is structured so future sync can move metadata
and files without changing the project data model.

## Metadata database

MongoDB, Supabase, or Postgres should store users, projects, prompt metadata,
clarification metadata, design option metadata, CAD plan metadata or paths,
revision metadata, export metadata, settings, feedback, and usage/payment metadata.

## Object storage

S3 or Supabase Storage should store sketches, generated FCStd files, STEP files,
STL files, preview images, Markdown notes, larger logs, and future drawings.

## Vector database

MongoDB Atlas Vector Search, Qdrant, Chroma, or LanceDB can store embeddings for
retrieval records generated in each project's memory/retrieval_index.json.

## Privacy

User prompts, sketches, CAD plans, and exported files may contain sensitive product
or invention details. Cloud sync must require explicit user consent and per-user
access controls.
"""
