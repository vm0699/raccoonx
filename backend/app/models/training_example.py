from typing import Any

from pydantic import BaseModel


class TrainingExample(BaseModel):
    schema_version: str
    example_id: str
    user_id: str
    project_id: str
    project_name: str
    created_at: str
    updated_at: str
    task_type: str
    input: dict[str, Any]
    output: dict[str, Any]
    quality: dict[str, Any]
    learning_tags: list[str]
    file_refs: dict[str, str]
