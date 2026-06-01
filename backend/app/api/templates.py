from fastapi import APIRouter

from app.models.template import Template, TemplateListResponse
from app.services.templates.template_store import TemplateStore

router = APIRouter(prefix="/templates", tags=["templates"])
template_store = TemplateStore()


@router.get("", response_model=TemplateListResponse)
def list_templates() -> TemplateListResponse:
    return TemplateListResponse(templates=template_store.list_templates())


@router.get("/{template_id}", response_model=Template)
def get_template(template_id: str) -> Template:
    return template_store.get_template(template_id)
