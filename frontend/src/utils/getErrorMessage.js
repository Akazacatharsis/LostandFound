export function getErrorMessage(error, fallback = "Request failed.") {
  const data = error?.response?.data;

  if (data?.detail) {
    return data.detail;
  }

  if (typeof data === "string" && data.trim()) {
    return data.trim();
  }

  if (data && typeof data === "object") {
    const joined = Object.values(data)
      .flat()
      .map((v) => String(v))
      .join("; ")
      .trim();
    if (joined) return joined;
  }

  if (error?.code === "ERR_NETWORK") {
    return `${fallback} (Network error: check backend on http://127.0.0.1:8000)`;
  }

  return fallback;
}
