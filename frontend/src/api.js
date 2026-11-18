const API_BASE = (import.meta.env.VITE_API_URL || "").replace(/\/$/, "");

async function getJson(path) {
  const response = await fetch(`${API_BASE}${path}`);
  if (!response.ok) {
    throw new Error(`Request failed: ${response.status} ${path}`);
  }
  return response.json();
}

export function fetchMovements() {
  return getJson("/api/movements");
}

export function fetchMetrics() {
  return getJson("/api/metrics");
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
  return new Intl.DateTimeFormat("en", { month: "short", year: "numeric" }).format(date);
}
