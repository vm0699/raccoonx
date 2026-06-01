export type ImageToPromptSession = {
  project_id: string;
  user_id: string;
  source_image_path: string;
  generated_prompt: string;
  detected_object_type: string;
  confidence: string;
  observed_features: string[];
  missing_information: string[];
  warnings: string[];
  status: string;
  next_step: string;
  created_at: string;
};

export type ImageToPromptResponse = {
  image_prompt: ImageToPromptSession;
};

export type UseImagePromptResponse = {
  session: {
    id: string;
    project_id: string;
    user_id: string;
    source: string;
    template_id: string | null;
    prompt: string;
    status: string;
    next_step: string;
    created_at: string;
    updated_at: string;
  };
};
