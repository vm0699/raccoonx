const apiBaseUrl =
  import.meta.env.VITE_RACCOONX_API_URL?.replace(/\/$/, "") ??
  "http://localhost:8000";

export class ApiError extends Error {
  status?: number;

  constructor(message: string, status?: number) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

type RequestOptions = {
  method?: "GET" | "POST" | "PATCH";
  body?: unknown;
};

export async function apiRequest<T>(
  path: string,
  options: RequestOptions = {},
): Promise<T> {
  const response = await fetch(`${apiBaseUrl}${path}`, {
    method: options.method ?? "GET",
    headers: {
      "Content-Type": "application/json",
    },
    body: options.body === undefined ? undefined : JSON.stringify(options.body),
  }).catch((error: unknown) => {
    throw new ApiError(
      "Backend is not running. Start FastAPI on http://localhost:8000 and try again.",
      error instanceof Error ? undefined : undefined,
    );
  });

  if (!response.ok) {
    let detail = `Request failed with status ${response.status}.`;
    try {
      const payload = (await response.json()) as {
        detail?: string;
        error?: { message?: string };
      };
      detail = payload.error?.message ?? payload.detail ?? detail;
    } catch {
      // Keep default detail for non-JSON responses.
    }
    throw new ApiError(detail, response.status);
  }

  return response.json() as Promise<T>;
}
