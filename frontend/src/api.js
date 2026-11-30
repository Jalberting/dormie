export async function api(path, { method = "GET", body, csrf, signal } = {}) {
  const headers = {};
  if (body !== undefined) headers["Content-Type"] = "application/json";
  if (csrf && method !== "GET") headers["X-CSRF-Token"] = csrf;

  const response = await fetch("/api" + path, {
    method,
    headers,
    signal,
    body: JSON.stringify(body),
  });
  const data = await response.json().catch(() => null);
  if (!response.ok) {
    const detail = Array.isArray(data?.detail)
      ? data.detail
          .map(({ field, message }) => field + ": " + message)
          .join(" · ")
      : data?.detail;
    throw Object.assign(
      new Error(detail || "Dormie could not complete the request. Try again."),
      {
        status: response.status,
      },
    );
  }
  return data;
}
