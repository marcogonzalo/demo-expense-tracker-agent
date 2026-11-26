import { formatMoney, formatMonth } from "../api";

function formatDay(iso) {
  if (!iso) return "—";
  const [year, month, day] = iso.split("-").map(Number);
  if (!year || !month || !day) return iso;
  const date = new Date(Date.UTC(year, month - 1, day));
  return new Intl.DateTimeFormat("es-ES", {
    day: "numeric",
    month: "short",
    year: "numeric",
    timeZone: "UTC",
  }).format(date);
}

export function excessDateRange(movements = [], peakMonth) {
  const excess = movements.filter(
    (row) => Number(row.necessity_level) >= 4 && Number(row.amount) < 0 && row.date,
  );
  const scoped = peakMonth
    ? excess.filter((row) => String(row.date).startsWith(peakMonth))
    : excess;
  const dates = scoped.map((row) => row.date).sort();
  if (!dates.length) {
    return { from: null, to: null, count: 0 };
  }
  return { from: dates[0], to: dates[dates.length - 1], count: scoped.length };
}

export default function MonthlyComparison({ metrics, excessRange }) {
  const average = metrics?.monthly_average ?? 0;
  const peak = metrics?.november_peak?.expense_total ?? 0;
  const peakMonth = metrics?.november_peak?.month;
  const delta = metrics?.comparison?.delta ?? 0;
  const deltaPct = metrics?.comparison?.delta_percentage ?? 0;
  const over = delta > 0;
  const range = excessRange || { from: null, to: null, count: 0 };
  const sameDay = range.from && range.to && range.from === range.to;

  return (
    <section className="rise h-full" style={{ animationDelay: "40ms" }}>
      <p className="text-sm uppercase tracking-[0.18em]" style={{ color: "var(--fg-muted)" }}>
        Pace check
      </p>
      <h2 className="mb-6 font-display text-2xl font-semibold tracking-tight sm:text-3xl">
        Key spend indicators
      </h2>

      <div className="grid gap-6 sm:grid-cols-3">
        <div>
          <p className="text-sm" style={{ color: "var(--fg-muted)" }}>
            Monthly average
          </p>
          <p className="mt-1 font-display text-3xl font-semibold tabular-nums tracking-tight">
            {formatMoney(average)}
          </p>
          <p className="mt-1 text-xs" style={{ color: "var(--fg-muted)" }}>
            Prior months vs {formatMonth(peakMonth)} peak {formatMoney(peak)}
          </p>
        </div>

        <div>
          <p className="text-sm" style={{ color: "var(--fg-muted)" }}>
            Excess dates
          </p>
          <p className="mt-1 font-display text-2xl font-semibold tracking-tight sm:text-3xl">
            {range.from
              ? sameDay
                ? formatDay(range.from)
                : `${formatDay(range.from)} → ${formatDay(range.to)}`
              : "—"}
          </p>
          <p className="mt-1 text-xs" style={{ color: "var(--fg-muted)" }}>
            {range.count
              ? `${range.count} high-necessity spends${peakMonth ? ` in ${formatMonth(peakMonth)}` : ""}`
              : "No level 4–5 spends in peak month"}
          </p>
        </div>

        <div>
          <p className="text-sm" style={{ color: "var(--fg-muted)" }}>
            Spend deviation
          </p>
          <p
            className="mt-1 font-display text-3xl font-semibold tabular-nums tracking-tight"
            style={{ color: over ? "var(--danger)" : "var(--accent)" }}
          >
            {over ? "+" : ""}
            {formatMoney(delta)}
          </p>
          <p className="mt-1 text-xs" style={{ color: over ? "var(--danger)" : "var(--fg-muted)" }}>
            {over ? "+" : ""}
            {deltaPct.toFixed(1)}% vs monthly average
          </p>
        </div>
      </div>
    </section>
  );
}
