export type ProjectBackupResponse = {
  status: string;
  backup_path: string;
  manifest_path: string;
};

export type ProjectExportBundleResponse = {
  status: string;
  bundle_path: string;
};
