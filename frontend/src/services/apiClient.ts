const apiBaseUrl =
  import.meta.env.VITE_API_BASE_URL?.replace(/\/$/, "") ??
  (import.meta.env.PROD ? window.location.origin : "");
let csrfTokenFromResponse: string | null = null;

export class ApiError extends Error {
  readonly status: number;

  constructor(message: string, status: number) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

async function responseErrorMessage(response: Response) {
  let payload: unknown;
  try {
    payload = await response.json();
  } catch {
    return `API request failed with status ${response.status}`;
  }

  if (
    payload &&
    typeof payload === "object" &&
    "detail" in payload &&
    typeof payload.detail === "string"
  ) {
    return payload.detail;
  }
  if (payload && typeof payload === "object" && !Array.isArray(payload)) {
    const messages = Object.entries(payload).flatMap(([field, value]) => {
      const entries = Array.isArray(value) ? value : [value];
      return entries
        .filter((entry): entry is string => typeof entry === "string")
        .map((entry) => `${field}: ${entry}`);
    });
    if (messages.length) return messages.join(" ");
  }
  return `API request failed with status ${response.status}`;
}

async function getCsrfToken() {
  const token =
    csrfTokenFromResponse ??
    document.cookie
      .split("; ")
      .find((cookie) => cookie.startsWith("csrftoken="))
      ?.slice("csrftoken=".length);
  if (token) return token;

  const response = await fetch(`${apiBaseUrl}/api/auth/csrf/`, {
    credentials: "include",
    headers: { Accept: "application/json" },
  });
  if (!response.ok) {
    throw new ApiError(await responseErrorMessage(response), response.status);
  }
  const payload = (await response.json()) as { csrfToken: string };
  csrfTokenFromResponse = payload.csrfToken;
  return payload.csrfToken;
}

export function updateApiCsrfToken(token: string | null) {
  csrfTokenFromResponse = token;
}

/**
 * The API client centralises the backend origin and response handling.
 * Feature-specific API functions can be added here in later phases.
 */
export async function getJson<TResponse>(
  path: string,
  query?: Record<string, string | number | undefined>,
): Promise<TResponse> {
  const searchParams = new URLSearchParams();
  Object.entries(query ?? {}).forEach(([key, value]) => {
    if (value !== undefined && value !== "") {
      searchParams.set(key, String(value));
    }
  });
  const queryString = searchParams.toString();
  const url = `${apiBaseUrl}${path}${queryString ? `?${queryString}` : ""}`;

  const response = await fetch(url, {
    credentials: "include",
    headers: { Accept: "application/json" },
  });

  if (!response.ok) {
    throw new ApiError(await responseErrorMessage(response), response.status);
  }

  return (await response.json()) as TResponse;
}

/**
 * Mutation requests share the same backend origin and explicit JSON handling
 * as reads, keeping form components independent from fetch details.
 */
export async function requestJson<TResponse>(
  path: string,
  method: "POST" | "PATCH" | "PUT" | "DELETE",
  body?: unknown,
): Promise<TResponse> {
  const token = await getCsrfToken();
  const response = await fetch(`${apiBaseUrl}${path}`, {
    method,
    credentials: "include",
    headers: {
      Accept: "application/json",
      "X-CSRFToken": token,
      ...(body === undefined ? {} : { "Content-Type": "application/json" }),
    },
    ...(body === undefined ? {} : { body: JSON.stringify(body) }),
  });
  if (!response.ok) {
    throw new ApiError(await responseErrorMessage(response), response.status);
  }
  if (response.status === 204) return undefined as TResponse;
  return (await response.json()) as TResponse;
}

export async function requestFormData<TResponse>(
  path: string,
  formData: FormData,
): Promise<TResponse> {
  const token = await getCsrfToken();
  const response = await fetch(`${apiBaseUrl}${path}`, {
    method: "POST",
    credentials: "include",
    headers: {
      Accept: "application/json",
      "X-CSRFToken": token,
    },
    body: formData,
  });
  if (!response.ok) {
    throw new ApiError(await responseErrorMessage(response), response.status);
  }
  return (await response.json()) as TResponse;
}
