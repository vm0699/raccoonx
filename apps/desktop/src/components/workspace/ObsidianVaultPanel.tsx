import type { VaultStatusResponse } from "../../types/memory";

type ObsidianVaultPanelProps = {
  vault: VaultStatusResponse | null;
};

function ObsidianVaultPanel({ vault }: ObsidianVaultPanelProps) {
  return (
    <div className="learning-subpanel">
      <strong>Obsidian vault</strong>
      <span className="muted-line">
        {vault?.exists ? "Vault ready" : "Vault will be created on build"}
      </span>
      {vault?.path ? <code>{vault.path}</code> : null}
    </div>
  );
}

export default ObsidianVaultPanel;
