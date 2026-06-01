import type { DesignOption } from "../../types/designOption";
import Button from "../ui/Button";
import PrimitivePreviewCanvas from "../viewer/PrimitivePreviewCanvas";

type DesignOptionCardProps = {
  isSelected: boolean;
  onSelect: (optionId: string) => void;
  option: DesignOption;
};

function DesignOptionCard({ isSelected, onSelect, option }: DesignOptionCardProps) {
  return (
    <div className={isSelected ? "design-option-card selected" : "design-option-card"}>
      <div>
        <span className="section-kicker">{option.style}</span>
        <h4>{option.name}</h4>
        <p>{option.description}</p>
      </div>
      <PrimitivePreviewCanvas compact label={option.name} preview={option.preview} />
      <div className="option-section">
        <strong>Estimated parameters</strong>
        <div className="option-param-grid">
          {Object.entries(option.estimated_parameters).slice(0, 6).map(([key, value]) => (
            <span key={key}>
              {key}: {String(value)}
            </span>
          ))}
        </div>
      </div>
      <div className="option-list-grid">
        <div>
          <strong>Pros</strong>
          <ul>
            {option.pros.map((pro) => (
              <li key={pro}>{pro}</li>
            ))}
          </ul>
        </div>
        <div>
          <strong>Cons</strong>
          <ul>
            {option.cons.map((con) => (
              <li key={con}>{con}</li>
            ))}
          </ul>
        </div>
      </div>
      <Button disabled={isSelected} onClick={() => onSelect(option.id)} variant="secondary">
        {isSelected ? "Selected" : "Select this option"}
      </Button>
    </div>
  );
}

export default DesignOptionCard;
