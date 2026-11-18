import { formatMoney } from "../api";

export default function CategoryBreakdown({ categories = [], totalExpense = 0 }) {
  return (
    <section className="rise" style={{ animationDelay: "80ms" }}>
      <div className="mb-4 flex items-end justify-between gap-4">
        <div>
          <p className="text-sm uppercase tracking-[0.18em]" style={{ color: "var(--fg-muted)" }}>
            Spend share
          </p>
          <h2 className="font-display text-3xl font-semibold tracking-tight">By category</h2>
        </div>
        <p className="text-sm" style={{ color: "var(--fg-muted)" }}>
          Total outflows {formatMoney(totalExpense)}
        </p>
      </div>

      <ul className="space-y-4">
        {categories.map((row, index) => (
          <li key={row.category}>
            <div className="mb-1.5 flex items-baseline justify-between gap-3">
              <span className="font-medium">{row.category}</span>
              <span className="tabular-nums text-sm" style={{ color: "var(--fg-muted)" }}>
                {row.percentage.toFixed(1)}% · {formatMoney(row.total)}
              </span>
            </div>
            <div
              className="h-2.5 overflow-hidden rounded-full"
              style={{ background: "var(--accent-soft)" }}
            >
              <div
                className="bar-fill h-full rounded-full"
                style={{
                  width: `${Math.max(row.percentage, 1.5)}%`,
                  background: "var(--accent)",
                  animationDelay: `${120 + index * 60}ms`,
                }}
              />
            </div>
          </li>
        ))}
        {categories.length === 0 && (
          <li style={{ color: "var(--fg-muted)" }}>No categorized expenses yet.</li>
        )}
      </ul>
    </section>
  );
}
