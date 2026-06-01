export type PromptSaveRequest = {
  user_id: string;
  prompt: string;
  source: string;
  template_id?: string | null;
};

export type PromptSession = {
  id: string;
  project_id: string;
  user_id: string;
  source: string;
  template_id?: string | null;
  prompt: string;
  status: string;
  next_step: string;
  created_at: string;
  updated_at: string;
};

export type PromptSessionResponse = {
  session: PromptSession;
};
