export type FreeCadStatusResponse = {
  configured: boolean;
  available: boolean;
  path: string | null;
  source: "settings" | "auto_detected" | null;
  message: string;
};

export type FreeCadPathUpdateRequest = {
  freecad_path: string;
};
