export type ExportItemStatus = {
  available: boolean;
  path: string | null;
};

export type ExportStatusResponse = {
  project_id: string;
  exports: {
    fcstd: ExportItemStatus;
    step: ExportItemStatus;
    stl: ExportItemStatus;
  };
};
