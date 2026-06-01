export type UserSettings = {
  freecad_path: string;
  openai_api_key_configured: boolean;
  theme: string;
  default_export_formats: string[];
  storage_mode: string;
  metadata_store: string;
  file_store: string;
};

export type SettingsUpdateRequest = Partial<
  Pick<UserSettings, "freecad_path" | "theme" | "default_export_formats">
>;
