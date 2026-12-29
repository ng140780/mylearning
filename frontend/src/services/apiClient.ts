const apiBaseUrl =
  import.meta.env.VITE_API_BASE_URL?.replace(/\/$/, "") ??
  "http://127.0.0.1:8000";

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
    throw new Error(`API request failed with status ${response.status}`);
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
  const response = await fetch(`${apiBaseUrl}${path}`, {
    method,
    credentials: "include",
    headers: {
      Accept: "application/json",
      ...(csrfCookie() ? { "X-CSRFToken": csrfCookie() as string } : {}),
      ...(body === undefined ? {} : { "Content-Type": "application/json" }),
    },
    ...(body === undefined ? {} : { body: JSON.stringify(body) }),
  });
  if (!response.ok) {
    const detail = await response.json().catch(() => null);
    throw new Error(
      typeof detail?.detail === "string"
        ? detail.detail
        : `API request failed with status ${response.status}`,
    );
  }
  if (response.status === 204) return undefined as TResponse;
  return (await response.json()) as TResponse;
}

export async function requestFormData<TResponse>(
  path: string,
  formData: FormData,
): Promise<TResponse> {
  const token = csrfCookie();
  const response = await fetch(`${apiBaseUrl}${path}`, {
    method: "POST",
    credentials: "include",
    headers: {
      Accept: "application/json",
      ...(token ? { "X-CSRFToken": token } : {}),
    },
    body: formData,
  });
  if (!response.ok) {
    const detail = await response.json().catch(() => null);
    throw new Error(
      typeof detail?.detail === "string"
        ? detail.detail
        : `API request failed with status ${response.status}`,
    );
  }
  return (await response.json()) as TResponse;
}

function csrfCookie() {
  return document.cookie
    .split("; ")
    .find((cookie) => cookie.startsWith("csrftoken="))
    ?.slice("csrftoken=".length);
}
