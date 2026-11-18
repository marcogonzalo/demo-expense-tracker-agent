export default function AdvicePanel({
  advice,
  loading,
  error,
  onGenerate,
}) {
  const sections = [
    { key: "patterns", title: "1. Patrones de consumo" },
    { key: "anomalies", title: "2. Casos que exceden los patrones" },
    { key: "actions", title: "3. Acciones sugeridas" },
  ];

  return (
    <section className="rise" style={{ animationDelay: "280ms" }}>
      <div className="mb-4 flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="text-sm uppercase tracking-[0.18em]" style={{ color: "var(--fg-muted)" }}>
            Advisor
          </p>
          <h2 className="font-display text-3xl font-semibold tracking-tight">
            Plan de ahorro
          </h2>
          <p className="mt-2 max-w-2xl text-sm leading-relaxed" style={{ color: "var(--fg-muted)" }}>
            Informe del asesor (System Two): patrones, excesos de noviembre y acciones concretas
            para el día a día. Puede tardar 1–2 minutos.
          </p>
        </div>
        <button
          type="button"
          onClick={onGenerate}
          disabled={loading}
          className="rounded-full border px-4 py-2 text-sm font-medium transition disabled:opacity-60"
          style={{
            borderColor: "var(--panel-line)",
            background: "var(--accent-soft)",
            color: "var(--fg)",
          }}
        >
          {loading ? "Analizando…" : "Generar consejo"}
        </button>
      </div>

      {error && (
        <p className="mb-4 text-sm" style={{ color: "var(--danger)" }}>
          {error}
        </p>
      )}

      {!advice && !loading && !error && (
        <p className="text-sm" style={{ color: "var(--fg-muted)" }}>
          Pulsa “Generar consejo” para pedir el diagnóstico al agente asesor.
        </p>
      )}

      {advice && (
        <div className="space-y-6">
          {sections.map((section) => (
            <article
              key={section.key}
              className="border-t pt-4"
              style={{ borderColor: "var(--panel-line)" }}
            >
              <h3 className="font-display text-xl font-semibold">{section.title}</h3>
              <p
                className="mt-2 whitespace-pre-wrap text-sm leading-relaxed"
                style={{ color: "var(--fg-muted)" }}
              >
                {advice.sections?.[section.key] || "—"}
              </p>
            </article>
          ))}
          {advice.model && (
            <p className="text-xs" style={{ color: "var(--fg-muted)" }}>
              Modelo: {advice.model}
            </p>
          )}
        </div>
      )}
    </section>
  );
}
