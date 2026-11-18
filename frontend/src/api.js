const API_BASE = (import.meta.env.VITE_API_URL || "").replace(/\/$/, "");

async function getJson(path, { retries = 4, delayMs = 400 } = {}) {
  let lastError;
  for (let attempt = 1; attempt <= retries; attempt += 1) {
    try {
      const response = await fetch(`${API_BASE}${path}`);
      if (!response.ok) {
        throw new Error(`Request failed: ${response.status} ${path}`);
      }
      return await response.json();
    } catch (error) {
      lastError = error;
      if (attempt === retries) break;
      await new Promise((resolve) => setTimeout(resolve, delayMs * attempt));
    }
  }
  throw lastError instanceof Error ? lastError : new Error(String(lastError));
}

export function fetchMovements() {
  return getJson("/api/movements");
}

export function fetchMetrics() {
  return getJson("/api/metrics");
}

export function fetchNecessityScale() {
  return getJson("/api/necessity-scale");
}

export async function requestAdvice() {
  const response = await fetch(`${API_BASE}/api/advice`, { method: "POST" });
  if (!response.ok) {
    throw new Error(`Request failed: ${response.status} /api/advice`);
  }
  return response.json();
}

export function formatMoney(value) {
  return new Intl.NumberFormat("es-ES", {
    style: "currency",
    currency: "EUR",
    maximumFractionDigits: 2,
  }).format(value);
}

export function formatMonth(ym) {
  if (!ym) return "—";
  const [year, month] = ym.split("-").map(Number);
  const date = new Date(Date.UTC(year, month - 1, 1));
  return new Intl.DateTimeFormat("en", {
    month: "short",
    year: "numeric",
  }).format(date);
}
