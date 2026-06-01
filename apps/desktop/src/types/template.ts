export type Template = {
  id: string;
  name: string;
  category: string;
  description: string;
  starter_prompt: string;
  default_parameters: Record<string, number | string | boolean>;
  supported_exports: string[];
};

export type TemplateListResponse = {
  templates: Template[];
};
