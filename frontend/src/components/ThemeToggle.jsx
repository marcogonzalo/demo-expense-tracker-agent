export default function ThemeToggle({ theme, onToggle }) {
  const isDark = theme === "dark";
  return (
    <button
      type="button"
      onClick={onToggle}
      aria-pressed={isDark}
      aria-label={isDark ? "Switch to light mode" : "Switch to dark mode"}
      className="rounded-full border px-3 py-1.5 text-sm font-medium transition"
      style={{
        borderColor: "var(--panel-line)",
        background: "var(--bg-elevated)",
        color: "var(--fg)",
      }}
    >
      {isDark ? "Light mode" : "Dark mode"}
    </button>
  );
}
