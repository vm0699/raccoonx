import { apiRequest } from "./apiClient";
import type { ImageToPromptResponse, UseImagePromptResponse } from "../types/imageToPrompt";

const apiBaseUrl =
  import.meta.env.VITE_RACCOONX_API_URL?.replace(/\/$/, "") ??
  "http://localhost:8000";

export async function generateImagePrompt(
  projectId: string,
  userId: string,
  image: File,
): Promise<ImageToPromptResponse> {
  const formData = new FormData();
  formData.append("user_id", userId);
  formData.append("image", image);

  const response = await fetch(
    `${apiBaseUrl}/sketch/projects/${encodeURIComponent(projectId)}/image-to-prompt`,
    {
      method: "POST",
      body: formData,
    },
  ).catch(() => {
    throw new Error("Backend is not running. Start FastAPI on http://localhost:8000 and try again.");
  });

  if (!response.ok) {
    const payload = (await response.json()) as {
      error?: { message?: string };
      detail?: string;
    };
    throw new Error(payload.error?.message ?? payload.detail ?? "Image-to-prompt failed.");
  }

  return response.json() as Promise<ImageToPromptResponse>;
}

export function getImagePrompt(projectId: string, userId: string) {
  return apiRequest<ImageToPromptResponse>(
    `/sketch/projects/${encodeURIComponent(projectId)}/image-to-prompt?user_id=${encodeURIComponent(userId)}`,
  );
}

export function useImagePrompt(projectId: string, userId: string, editedPrompt: string) {
  return apiRequest<UseImagePromptResponse>(
    `/sketch/projects/${encodeURIComponent(projectId)}/use-image-prompt`,
    {
      method: "POST",
      body: {
        user_id: userId,
        edited_prompt: editedPrompt,
      },
    },
  );
}
