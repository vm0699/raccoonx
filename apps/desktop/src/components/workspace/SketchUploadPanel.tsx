import { useEffect, useState } from "react";
import { generateImagePrompt, getImagePrompt, useImagePrompt } from "../../services/sketchService";
import type { ImageToPromptSession } from "../../types/imageToPrompt";
import Button from "../ui/Button";
import ImagePromptEditor from "./ImagePromptEditor";

type SketchUploadPanelProps = {
  onAccepted: (prompt: string) => void;
  onHistory: (message: string) => void;
  projectId: string;
  userId: string;
};

function SketchUploadPanel({
  onAccepted,
  onHistory,
  projectId,
  userId,
}: SketchUploadPanelProps) {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [session, setSession] = useState<ImageToPromptSession | null>(null);
  const [editedPrompt, setEditedPrompt] = useState("");
  const [isGenerating, setIsGenerating] = useState(false);
  const [isAccepting, setIsAccepting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    getImagePrompt(projectId, userId)
      .then((response) => {
        setSession(response.image_prompt);
        setEditedPrompt(response.image_prompt.generated_prompt);
      })
      .catch(() => {
        setSession(null);
      });
  }, [projectId, userId]);

  const handleGenerate = async () => {
    if (!selectedFile) {
      setError("Choose an image before generating an editable prompt.");
      return;
    }
    setIsGenerating(true);
    setError(null);
    onHistory("Sketch uploaded. Analyzing sketch and creating CAD prompt...");
    try {
      const response = await generateImagePrompt(projectId, userId, selectedFile);
      setSession(response.image_prompt);
      setEditedPrompt(response.image_prompt.generated_prompt);
      onHistory("Sketch converted into editable CAD prompt.");
    } catch (generateError) {
      setError(generateError instanceof Error ? generateError.message : "Image-to-prompt failed.");
    } finally {
      setIsGenerating(false);
    }
  };

  const handleAccept = async () => {
    setIsAccepting(true);
    setError(null);
    try {
      await useImagePrompt(projectId, userId, editedPrompt);
      onAccepted(editedPrompt);
      onHistory("Image prompt saved. Start clarification when ready.");
    } catch (acceptError) {
      setError(acceptError instanceof Error ? acceptError.message : "Unable to save image prompt.");
    } finally {
      setIsAccepting(false);
    }
  };

  return (
    <div className="sketch-upload-panel">
      <div>
        <span className="section-kicker">Sketch Convert</span>
        <h3>Generate editable CAD prompt</h3>
        <p>PNG, JPG, JPEG, and WEBP. Maximum 10 MB.</p>
      </div>
      <input
        accept="image/png,image/jpeg,image/webp"
        onChange={(event) => setSelectedFile(event.target.files?.[0] ?? null)}
        type="file"
      />
      <Button disabled={isGenerating} onClick={handleGenerate}>
        {isGenerating ? "Analyzing sketch and creating CAD prompt..." : "Generate Editable Prompt"}
      </Button>

      {session ? (
        <ImagePromptEditor
          editedPrompt={editedPrompt}
          isAccepting={isAccepting}
          onAccept={handleAccept}
          onChange={setEditedPrompt}
          session={session}
        />
      ) : null}

      {error ? <div className="error-message">{error}</div> : null}
    </div>
  );
}

export default SketchUploadPanel;
