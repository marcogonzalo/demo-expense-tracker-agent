"""Fase 4 analyst: System Two advisor that diagnoses spend and suggests savings actions."""

from __future__ import annotations

from collections import defaultdict
from typing import Any

from src.config import OPENROUTER_ANALYST_MODEL
from src.db import ExpenseDB
from src.llm import OpenRouterClient
from src.tools import read_analyzed_movements

# Keep enough room for a long Spanish three-block report.
ANALYST_MAX_TOKENS = 3500

ANALYST_SYSTEM_PROMPT = """
Eres un asesor financiero personal experto, cercano y claro.
Tu lector NO tiene formación financiera: habla en español sencillo, sin jerga,
y traduce cada idea a una acción concreta de día a día (apps del móvil, límites
semanales, hábitos de compra, recordatorios).

Debes basarte SOLO en el dossier analítico que te entrega la tool
`read_analyzed_movements` (fecha, importe, categoría, nivel de necesidad y
resúmenes mensuales). No inventes cifras. Si calculas un impacto, muestra la
cuenta en euros.

Estructura OBLIGATORIA del informe (usa exactamente estos tres encabezados):

## 1. Patrones de consumo identificados
Describe el comportamiento habitual de gasto y la capacidad de ahorro entre junio
y octubre (meses "normales"). Incluye categorías que más pesan y qué parece
justificado (niveles 1-2) frente a ocio/compras repetidas.

## 2. Casos que exceden los patrones
Detecta la ráfaga de compras prescindibles/innecesarias (niveles 4-5) en la
última semana de noviembre. Calcula el impacto de esa ráfaga sobre el ahorro
acumulado de los meses previos (junio-octubre). Sé específico con fechas e importes.

## 3. Acciones sugeridas
Propón 4 a 6 medidas concretas y realistas para mejorar el ahorro:
- límites por categoría (Ocio, Compras, etc.)
- reglas para campañas de descuentos / Black Friday-like weeks
- hábitos diarios o semanales fáciles de empezar esta misma semana
Cada acción: qué hacer, cuánto aprox. proteger en €, y por qué ayuda.

Tono: experto pero didáctico. Preciso. Sin sermones. Sin relleno.
""".strip()


class Analyst:
    """Advisor that reads TinyDB via the analytical tool, then asks a System Two model."""

    def __init__(
        self,
        *,
        llm: OpenRouterClient | Any | None = None,
        db: ExpenseDB | None = None,
        model: str | None = None,
    ) -> None:
        self.db = db
        self.model = model or OPENROUTER_ANALYST_MODEL
        self.llm = llm or OpenRouterClient(model=self.model, timeout=240.0)

    def run(self, user_message: str | None = None) -> dict[str, Any]:
        """Load movements with the analytical tool and generate the savings report."""
        print("analyst_model", self.model)
        # S1: analytical read tool over TinyDB (date, amount, category, necessity).
        movements = read_analyzed_movements(db=self.db)
        dossier = build_analyst_dossier(movements)
        print("analyst_movements", len(movements))

        prompt = user_message or (
            "Aquí tienes el dossier de la tool read_analyzed_movements. "
            "Genera el informe completo en tres bloques para mejorar mi ahorro.\n\n"
            f"{dossier}"
        )
        assistant = self.llm.chat(
            [
                {"role": "system", "content": ANALYST_SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
            max_tokens=ANALYST_MAX_TOKENS,
        )
        report = assistant.get("content") or ""
        payload = {
            "model": self.model,
            "report": report,
            "sections": _split_sections(report),
            "movements_analyzed": len(movements),
        }
        print("analyst_report_chars", len(report))
        return payload


def build_analyst_dossier(movements: list[dict[str, Any]]) -> str:
    """Compress TinyDB movements into a dossier the reasoner can finish quickly."""
    monthly = defaultdict(lambda: {"income": 0.0, "expense": 0.0})
    necessity_counts: dict[int, int] = defaultdict(int)
    category_expense: dict[str, float] = defaultdict(float)
    november_spike: list[dict[str, Any]] = []

    for row in movements:
        date = str(row.get("date") or "")
        amount = float(row.get("amount") or 0)
        month = date[:7]
        if amount >= 0:
            monthly[month]["income"] += amount
        else:
            spent = abs(amount)
            monthly[month]["expense"] += spent
            category = str(row.get("category") or "Otros")
            category_expense[category] += spent
            level = row.get("necessity_level")
            if level is not None:
                necessity_counts[int(level)] += 1
            if date >= "2026-11-22" and int(level or 0) >= 4:
                november_spike.append(row)

    baseline_months = [m for m in sorted(monthly) if m < "2026-11"]
    baseline_savings = sum(
        monthly[m]["income"] - monthly[m]["expense"] for m in baseline_months
    )
    spike_total = sum(abs(float(r.get("amount") or 0)) for r in november_spike)

    lines = [
        "DOSSIER read_analyzed_movements",
        f"total_movements={len(movements)}",
        f"baseline_months={','.join(baseline_months)}",
        f"baseline_savings_eur={baseline_savings:.2f}",
        f"november_last_week_level_4_5_total_eur={spike_total:.2f}",
        "monthly_totals:",
    ]
    for month in sorted(monthly):
        income = monthly[month]["income"]
        expense = monthly[month]["expense"]
        lines.append(
            f"- {month}: income={income:.2f} expense={expense:.2f} net={income - expense:.2f}"
        )

    lines.append("necessity_counts:")
    for level in sorted(necessity_counts):
        lines.append(f"- level_{level}={necessity_counts[level]}")

    lines.append("category_expense_totals:")
    for category, total in sorted(category_expense.items(), key=lambda item: -item[1]):
        lines.append(f"- {category}={total:.2f}")

    lines.append("november_last_week_level_4_5_items:")
    for row in sorted(november_spike, key=lambda item: str(item.get("date") or "")):
        lines.append(
            f"- {row.get('date')}|{row.get('concept')}|{row.get('amount')}|"
            f"{row.get('category')}|L{row.get('necessity_level')}"
        )

    lines.append("all_movements_compact:")
    for row in movements:
        lines.append(
            f"- {row.get('date')}|{row.get('concept')}|{row.get('amount')}|"
            f"{row.get('category')}|L{row.get('necessity_level')}"
        )
    return "\n".join(lines)


def _split_sections(report: str) -> dict[str, str]:
    """Best-effort split of the three mandatory markdown sections."""
    keys = [
        ("patterns", "## 1. Patrones de consumo identificados"),
        ("anomalies", "## 2. Casos que exceden los patrones"),
        ("actions", "## 3. Acciones sugeridas"),
    ]
    positions: list[tuple[str, int]] = []
    text = report or ""
    for key, heading in keys:
        idx = text.find(heading)
        if idx >= 0:
            positions.append((key, idx))
    positions.sort(key=lambda item: item[1])
    sections = {"patterns": "", "anomalies": "", "actions": ""}
    for i, (key, start) in enumerate(positions):
        end = positions[i + 1][1] if i + 1 < len(positions) else len(text)
        chunk = text[start:end].strip()
        lines = chunk.splitlines()
        sections[key] = "\n".join(lines[1:]).strip() if lines else chunk
    return sections


def main() -> None:
    """CLI entry: ``python -m src.agents.analyst``."""
    analyst = Analyst()
    result = analyst.run()
    print("report", result["report"])


if __name__ == "__main__":
    main()
