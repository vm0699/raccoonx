import Badge from "../ui/Badge";
import Card from "../ui/Card";
import type { Template } from "../../types/template";

type TemplateCardProps = {
  template: Template;
  disabled?: boolean;
  onSelect: (template: Template) => void;
};

function TemplateCard({ template, disabled = false, onSelect }: TemplateCardProps) {
  return (
    <button
      className="template-button"
      disabled={disabled}
      onClick={() => onSelect(template)}
      type="button"
    >
      <Card className="template-card" tone="soft">
        <span>{template.name}</span>
        <Badge tone="soft">Template</Badge>
      </Card>
    </button>
  );
}

export default TemplateCard;
