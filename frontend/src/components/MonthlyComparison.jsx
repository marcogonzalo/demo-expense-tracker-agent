import { formatMoney, formatMonth } from "../api";

export default function MonthlyComparison({ metrics }) {
  const average = metrics?.monthly_average ?? 0;
  const peak = metrics?.november_peak?.expense_total ?? 0;
  const peakMonth = metrics?.november_peak?.month;
  const delta = metrics?.comparison?.delta ?? 0;
  const deltaPct = metrics?.comparison?.delta_percentage ?? 0;
  const over = delta > 0;

  return (
    <section className="rise" style={{ animationDelay: "160ms" }}>
      <p className="text-sm uppercase tracking-[0.18em]" style={{ color: "var(--fg-muted)" }}>
        Pace check
      </p>
      <h2 className="mb-6 font-display text-3xl font-semibold tracking-tight">
        Average vs November peak
      </h2>

      <div className="grid gap-6 sm:grid-cols-2">
        <div>
          <p className="text-sm" style={{ color: "var(--fg-muted)" }}>
            Prior monthly average
          </p>
          <p className="mt-1 font-display text-4xl font-semibold tabular-nums tracking-tight">
            {formatMoney(average)}
          </p>
        </div>
        <div>
          <p className="text-sm" style={{ color: "var(--fg-muted)" }}>
            {formatMonth(peakMonth)} peak
          </p>
          <p
            className="mt-1 font-display text-4xl font-semibold tabular-nums tracking-tight"
            style={{ color: over ? "var(--danger)" : "var(--accent)" }}
          >
            {formatMoney(peak)}
          </p>
        </div>
      </div>

      <p className="mt-6 text-sm leading-relaxed" style={{ color: "var(--fg-muted)" }}>
        November sits{" "}
        <span className="font-semibold" style={{ color: over ? "var(--danger)" : "var(--accent)" }}>
          {over ? "+" : ""}
          {formatMoney(delta)} ({over ? "+" : ""}
          {deltaPct.toFixed(1)}%)
        </span>{" "}
        relative to the prior-month average.
      </p>
    </section>
  );
}
