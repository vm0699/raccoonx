import { apiRequest } from "./apiClient";
import type { Template, TemplateListResponse } from "../types/template";

export function listTemplates() {
  return apiRequest<TemplateListResponse>("/templates");
}

export function getTemplate(templateId: string) {
  return apiRequest<Template>(`/templates/${encodeURIComponent(templateId)}`);
}
