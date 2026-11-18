import { useEffect, useState } from "react";
import {
  fetchMetrics,
  fetchMovements,
  fetchNecessityScale,
  formatMoney,
  requestAdvice,
} from "./api";
import AdvicePanel from "./components/AdvicePanel";
import CategoryBreakdown from "./components/CategoryBreakdown";
import MonthlyComparison from "./components/MonthlyComparison";
import NecessityLegend from "./components/NecessityLegend";
import ThemeToggle from "./components/ThemeToggle";
import TransactionList from "./components/TransactionList";

const THEME_KEY = "ledger-theme";

function readInitialTheme() {
  const saved = localStorage.getItem(THEME_KEY);
  if (saved === "light" || saved === "dark") return saved;
  return "dark";
}

export default function App() {
  const [theme, setTheme] = useState(readInitialTheme);
  const [metrics, setMetrics] = useState(null);
  const [movements, setMovements] = useState([]);
  const [necessityLevels, setNecessityLevels] = useState([]);
  const [advice, setAdvice] = useState(null);
  const [adviceLoading, setAdviceLoading] = useState(false);
  const [adviceError, setAdviceError] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    document.documentElement.classList.toggle("dark", theme === "dark");
    localStorage.setItem(THEME_KEY, theme);
  }, [theme]);

  useEffect(() => {
    const controller = new AbortController();
    async function load() {
      setLoading(true);
      setError("");
      try {
        const [metricsPayload, movementsPayload, scalePayload] = await Promise.all([
          fetchMetrics(),
          fetchMovements(),
          fetchNecessityScale(),
        ]);
        if (controller.signal.aborted) return;
        setMetrics(metricsPayload);
        setMovements(movementsPayload.items || []);
        setNecessityLevels(scalePayload.levels || []);
      } catch (err) {
        if (controller.signal.aborted) return;
        const message = err instanceof Error ? err.message : "Failed to load dashboard data";
        setError(
          message === "Failed to fetch"
            ? "API unreachable. Is backend-dev healthy on :8000?"
            : message,
        );
      } finally {
        if (!controller.signal.aborted) setLoading(false);
      }
    }
    load();
    return () => controller.abort();
  }, []);

  async function handleGenerateAdvice() {
    setAdviceLoading(true);
    setAdviceError("");
    try {
      const payload = await requestAdvice();
      setAdvice(payload);
    } catch (err) {
      setAdviceError(err instanceof Error ? err.message : "No se pudo generar el consejo");
    } finally {
      setAdviceLoading(false);
    }
  }

  const topCategory = metrics?.by_category?.[0];
  const excessiveCount = movements.filter(
    (row) => Number(row.necessity_level) >= 4 && Number(row.amount) < 0,
  ).length;

  return (
    <div className="mx-auto min-h-screen max-w-6xl px-5 py-8 sm:px-8 sm:py-12">
      <header className="rise mb-10 flex flex-wrap items-start justify-between gap-6">
        <div>
          <p
            className="font-display text-5xl font-semibold tracking-tight sm:text-6xl"
            style={{ letterSpacing: "-0.03em" }}
          >
            Ledger
          </p>
          <p className="mt-3 max-w-xl text-base leading-relaxed" style={{ color: "var(--fg-muted)" }}>
            Personal spend radar: category pressure, necessity judgment, November spike vs calm
            months, and every categorized movement in one place.
          </p>
        </div>
        <ThemeToggle
          theme={theme}
          onToggle={() => setTheme((current) => (current === "dark" ? "light" : "dark"))}
        />
      </header>

      {loading && (
        <p className="rise mb-8" style={{ color: "var(--fg-muted)" }}>
          Loading movements…
        </p>
      )}
      {error && (
        <p
          className="rise mb-8 rounded-lg px-4 py-3 text-sm"
          style={{ background: "var(--accent-soft)", color: "var(--danger)" }}
        >
          {error}
        </p>
      )}

      {!loading && !error && (
        <>
          <section
            className="rise mb-10 grid gap-6 border-y py-6 sm:grid-cols-4"
            style={{ borderColor: "var(--panel-line)" }}
          >
            <div>
              <p className="text-sm" style={{ color: "var(--fg-muted)" }}>
                Total spent
              </p>
              <p className="mt-1 font-display text-3xl font-semibold tabular-nums">
                {formatMoney(metrics?.total_expense || 0)}
              </p>
            </div>
            <div>
              <p className="text-sm" style={{ color: "var(--fg-muted)" }}>
                Heaviest category
              </p>
              <p className="mt-1 font-display text-3xl font-semibold">
                {topCategory?.category || "—"}
              </p>
              {topCategory && (
                <p className="text-sm tabular-nums" style={{ color: "var(--fg-muted)" }}>
                  {topCategory.percentage.toFixed(1)}% of outflows
                </p>
              )}
            </div>
            <div>
              <p className="text-sm" style={{ color: "var(--fg-muted)" }}>
                Tracked movements
              </p>
              <p className="mt-1 font-display text-3xl font-semibold tabular-nums">
                {movements.length}
              </p>
            </div>
            <div>
              <p className="text-sm" style={{ color: "var(--fg-muted)" }}>
                Excessive / unnecessary
              </p>
              <p
                className="mt-1 font-display text-3xl font-semibold tabular-nums"
                style={{ color: excessiveCount ? "var(--danger)" : "var(--accent)" }}
              >
                {excessiveCount}
              </p>
            </div>
          </section>

          <div className="grid gap-12 lg:grid-cols-[1.1fr_0.9fr]">
            <CategoryBreakdown
              categories={metrics?.by_category || []}
              totalExpense={metrics?.total_expense || 0}
            />
            <MonthlyComparison metrics={metrics} />
          </div>

          <div className="mt-14 grid gap-12 lg:grid-cols-[0.85fr_1.15fr]">
            <NecessityLegend levels={necessityLevels} />
            <TransactionList items={movements} />
          </div>

          <div className="mt-14">
            <AdvicePanel
              advice={advice}
              loading={adviceLoading}
              error={adviceError}
              onGenerate={handleGenerateAdvice}
            />
          </div>
        </>
      )}
    </div>
  );
}
