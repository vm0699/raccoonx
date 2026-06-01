import type { ImageToPromptSession } from "../../types/imageToPrompt";
import Button from "../ui/Button";

type ImagePromptEditorProps = {
  editedPrompt: string;
  isAccepting: boolean;
  onAccept: () => void;
  onChange: (value: string) => void;
  session: ImageToPromptSession;
};

function ImagePromptEditor({
  editedPrompt,
  isAccepting,
  onAccept,
  onChange,
  session,
}: ImagePromptEditorProps) {
  return (
    <div className="image-prompt-editor">
      <label className="prompt-label" htmlFor="image-generated-prompt">
        Editable CAD prompt
      </label>
      <textarea
        id="image-generated-prompt"
        onChange={(event) => onChange(event.target.value)}
        rows={7}
        value={editedPrompt}
      />

      <div className="image-prompt-meta">
        <span>Detected: {session.detected_object_type}</span>
        <span>Confidence: {session.confidence}</span>
      </div>

      {session.observed_features.length > 0 ? (
        <div className="image-prompt-list">
          <strong>Observed features</strong>
          <ul>
            {session.observed_features.map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ul>
        </div>
      ) : null}

      {session.missing_information.length > 0 ? (
        <div className="image-prompt-list">
          <strong>Missing information</strong>
          <ul>
            {session.missing_information.map((item) => (
              <li key={item}>{item}</li>
            ))}
          </ul>
        </div>
      ) : null}

      {session.warnings.length > 0 ? (
        <div className="viewer-warning-block">
          {session.warnings.map((item) => (
            <span key={item}>{item}</span>
          ))}
        </div>
      ) : null}

      <Button disabled={isAccepting} onClick={onAccept}>
        {isAccepting ? "Saving Prompt..." : "Use This Prompt"}
      </Button>
    </div>
  );
}

export default ImagePromptEditor;
