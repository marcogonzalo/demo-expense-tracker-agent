import { formatMoney } from "../api";

export default function TransactionList({ items = [] }) {
  return (
    <section className="rise" style={{ animationDelay: "240ms" }}>
      <div className="mb-4 flex items-end justify-between gap-4">
        <div>
          <p className="text-sm uppercase tracking-[0.18em]" style={{ color: "var(--fg-muted)" }}>
            Ledger
          </p>
          <h2 className="font-display text-3xl font-semibold tracking-tight">Transactions</h2>
        </div>
        <p className="text-sm tabular-nums" style={{ color: "var(--fg-muted)" }}>
          {items.length} rows
        </p>
      </div>

      <div className="overflow-x-auto">
        <table className="w-full min-w-[760px] border-collapse text-left text-sm">
          <thead>
            <tr style={{ color: "var(--fg-muted)" }}>
              <th className="border-b py-3 pr-4 font-medium" style={{ borderColor: "var(--panel-line)" }}>
                Date
              </th>
              <th className="border-b py-3 pr-4 font-medium" style={{ borderColor: "var(--panel-line)" }}>
                Concept
              </th>
              <th className="border-b py-3 pr-4 font-medium" style={{ borderColor: "var(--panel-line)" }}>
                Category
              </th>
              <th className="border-b py-3 pr-4 font-medium" style={{ borderColor: "var(--panel-line)" }}>
                Necessity
              </th>
              <th
                className="border-b py-3 text-right font-medium"
                style={{ borderColor: "var(--panel-line)" }}
              >
                Amount
              </th>
            </tr>
          </thead>
          <tbody>
            {items.map((row) => {
              const expense = Number(row.amount) < 0;
              return (
                <tr key={row.id || `${row.date}-${row.concept}-${row.amount}`}>
                  <td
                    className="border-b py-3 pr-4 tabular-nums"
                    style={{ borderColor: "var(--panel-line)", color: "var(--fg-muted)" }}
                  >
                    {row.date}
                  </td>
                  <td className="border-b py-3 pr-4" style={{ borderColor: "var(--panel-line)" }}>
                    {row.concept}
                  </td>
                  <td
                    className="border-b py-3 pr-4"
                    style={{ borderColor: "var(--panel-line)", color: "var(--fg-muted)" }}
                  >
                    {row.category || "—"}
                  </td>
                  <td className="border-b py-3 pr-4" style={{ borderColor: "var(--panel-line)" }}>
                    {row.necessity_label ? (
                      <span title={row.necessity_description || ""}>
                        <span
                          className="font-medium"
                          style={{ color: row.necessity_color || "var(--fg)" }}
                        >
                          {row.necessity_level}. {row.necessity_label}
                        </span>
                      </span>
                    ) : (
                      <span style={{ color: "var(--fg-muted)" }}>—</span>
                    )}
                  </td>
                  <td
                    className="border-b py-3 text-right font-medium tabular-nums"
                    style={{
                      borderColor: "var(--panel-line)",
                      color: expense ? "var(--danger)" : "var(--accent)",
                    }}
                  >
                    {formatMoney(Number(row.amount))}
                  </td>
                </tr>
              );
            })}
            {items.length === 0 && (
              <tr>
                <td colSpan={5} className="py-6" style={{ color: "var(--fg-muted)" }}>
                  No movements loaded. Run the Fase 1 ingester first.
                </td>
              </tr>
            )}
          </tbody>
        </table>
      </div>
    </section>
  );
}
