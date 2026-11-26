import { formatMoney } from "../api";

const SLICE_COLORS = [
  "#12a867",
  "#ff7a59",
  "#3d8bfd",
  "#e6b800",
  "#c4782e",
  "#2aa8a0",
  "#d45d8c",
  "#6b8f71",
];

function polarToCartesian(cx, cy, radius, angleDeg) {
  const rad = ((angleDeg - 90) * Math.PI) / 180;
  return {
    x: cx + radius * Math.cos(rad),
    y: cy + radius * Math.sin(rad),
  };
}

function describeSlice(cx, cy, radius, startAngle, endAngle) {
  const start = polarToCartesian(cx, cy, radius, endAngle);
  const end = polarToCartesian(cx, cy, radius, startAngle);
  const largeArc = endAngle - startAngle > 180 ? 1 : 0;
  return [
    `M ${cx} ${cy}`,
    `L ${start.x} ${start.y}`,
    `A ${radius} ${radius} 0 ${largeArc} 0 ${end.x} ${end.y}`,
    "Z",
  ].join(" ");
}

export default function CategoryBreakdown({ categories = [], totalExpense = 0 }) {
  const size = 220;
  const cx = size / 2;
  const cy = size / 2;
  const radius = 96;
  let angle = 0;

  const slices = categories.map((row, index) => {
    const sweep = totalExpense > 0 ? (row.total / totalExpense) * 360 : 0;
    const startAngle = angle;
    const endAngle = angle + Math.max(sweep, categories.length === 1 ? 360 : 0.01);
    angle = endAngle;
    return {
      ...row,
      path: describeSlice(cx, cy, radius, startAngle, endAngle),
      color: SLICE_COLORS[index % SLICE_COLORS.length],
    };
  });

  return (
    <section className="rise h-full" style={{ animationDelay: "80ms" }}>
      <div className="mb-4">
        <p className="text-sm uppercase tracking-[0.18em]" style={{ color: "var(--fg-muted)" }}>
          Spend share
        </p>
        <h2 className="font-display text-2xl font-semibold tracking-tight sm:text-3xl">
          By category
        </h2>
        <p className="mt-1 text-sm" style={{ color: "var(--fg-muted)" }}>
          Total outflows {formatMoney(totalExpense)}
        </p>
      </div>

      {categories.length === 0 ? (
        <p style={{ color: "var(--fg-muted)" }}>No categorized expenses yet.</p>
      ) : (
        <div className="flex flex-col items-center gap-6 sm:flex-row sm:items-start">
          <svg
            viewBox={`0 0 ${size} ${size}`}
            width={size}
            height={size}
            className="shrink-0"
            role="img"
            aria-label="Category spend pie chart"
          >
            {slices.map((slice) => (
              <path
                key={slice.category}
                d={slice.path}
                fill={slice.color}
                stroke="var(--bg)"
                strokeWidth="2"
              >
                <title>
                  {slice.category}: {slice.percentage.toFixed(1)}% · {formatMoney(slice.total)}
                </title>
              </path>
            ))}
          </svg>

          <ul className="w-full min-w-0 space-y-2.5">
            {slices.map((slice) => (
              <li key={slice.category} className="flex items-center justify-between gap-3 text-sm">
                <span className="flex min-w-0 items-center gap-2">
                  <span
                    className="h-2.5 w-2.5 shrink-0 rounded-sm"
                    style={{ background: slice.color }}
                    aria-hidden
                  />
                  <span className="truncate font-medium">{slice.category}</span>
                </span>
                <span className="shrink-0 tabular-nums" style={{ color: "var(--fg-muted)" }}>
                  {slice.percentage.toFixed(1)}%
                </span>
              </li>
            ))}
          </ul>
        </div>
      )}
    </section>
  );
}
