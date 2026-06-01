import Card from "../ui/Card";
import type { DesignOption } from "../../types/designOption";
import DesignOptionCard from "./DesignOptionCard";

type DesignOptionsPanelProps = {
  isGenerating: boolean;
  onGenerate: (count: number) => void;
  onSelect: (optionId: string) => void;
  options: DesignOption[];
  selectedOptionId: string | null;
  showGenerator: boolean;
  templateName?: string;
};

function DesignOptionsPanel({
  isGenerating,
  onGenerate,
  onSelect,
  options,
  selectedOptionId,
  showGenerator,
  templateName,
}: DesignOptionsPanelProps) {
  const counts = [1, 2, 3, 4];

  return (
    <Card className="workspace-panel">
      <h3>Design Options</h3>
      {options.length > 0 ? (
        <div className="design-options-list">
          {options.map((option) => (
            <DesignOptionCard
              isSelected={selectedOptionId === option.id}
              key={option.id}
              onSelect={onSelect}
              option={option}
            />
          ))}
        </div>
      ) : showGenerator ? (
        <div className="option-count-panel">
          <p>Choose design option count.</p>
          <div className="count-button-row">
            {counts.map((count) => (
              <button
                className={count === 3 ? "mode-button mode-button-active" : "mode-button"}
                disabled={isGenerating}
                key={count}
                onClick={() => onGenerate(count)}
                type="button"
              >
                {count}
              </button>
            ))}
          </div>
          <button
            className="button button-primary"
            disabled={isGenerating}
            onClick={() => onGenerate(3)}
            type="button"
          >
            {isGenerating ? "Generating design options..." : "Generate design options"}
          </button>
        </div>
      ) : (
        <div className="compact-empty-state">
          {templateName
            ? `${templateName} starter prompt is ready. Design options will appear after clarification.`
            : "Design options will appear after clarification."}
        </div>
      )}
    </Card>
  );
}

export default DesignOptionsPanel;
