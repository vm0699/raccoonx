from pydantic import BaseModel


class Template(BaseModel):
    id: str
    name: str
    category: str
    description: str
    starter_prompt: str
    default_parameters: dict[str, int | float | str | bool]
    supported_exports: list[str]


class TemplateListResponse(BaseModel):
    templates: list[Template]
