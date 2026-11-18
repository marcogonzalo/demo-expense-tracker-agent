export default function NecessityLegend({ levels = [] }) {
  if (!levels.length) return null;
  return (
    <section className="rise" style={{ animationDelay: "200ms" }}>
      <p className="text-sm uppercase tracking-[0.18em]" style={{ color: "var(--fg-muted)" }}>
        Judgment key
      </p>
      <h2 className="mb-4 font-display text-3xl font-semibold tracking-tight">Necessity scale</h2>
      <ol className="space-y-3">
        {levels.map((level) => (
          <li key={level.level} className="flex gap-3">
            <span
              className="mt-1 h-3 w-3 shrink-0 rounded-full"
              style={{ background: level.color }}
              aria-hidden
            />
            <div>
              <p className="font-medium" style={{ color: level.color }}>
                {level.level}. {level.label}
              </p>
              <p className="text-sm leading-relaxed" style={{ color: "var(--fg-muted)" }}>
                {level.description}
              </p>
            </div>
          </li>
        ))}
      </ol>
    </section>
  );
}
