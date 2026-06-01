import type { ReactNode } from "react";
import Badge from "../ui/Badge";
import Card from "../ui/Card";

type ActionCardProps = {
  title: string;
  description: string;
  icon: ReactNode;
  disabled?: boolean;
  statusLabel?: string;
  onClick?: () => void;
};

function ActionCard({
  title,
  description,
  icon,
  disabled = false,
  statusLabel,
  onClick,
}: ActionCardProps) {
  return (
    <button
      className="action-card"
      disabled={disabled}
      onClick={onClick}
      type="button"
    >
      <Card>
        <div className="action-card-header">
          <span className="action-icon" aria-hidden="true">
            {icon}
          </span>
          {statusLabel ? <Badge tone="soft">{statusLabel}</Badge> : null}
        </div>
        <h3>{title}</h3>
        <p>{description}</p>
      </Card>
    </button>
  );
}

export default ActionCard;
