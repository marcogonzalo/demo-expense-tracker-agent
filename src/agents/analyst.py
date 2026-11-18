"""Fase 4 analyst: System Two advisor that diagnoses spend and suggests savings actions."""

from __future__ import annotations

from typing import Any

from src.agent import Agent
from src.config import OPENROUTER_ANALYST_MODEL
from src.db import ExpenseDB
from src.llm import OpenRouterClient
from src.tools import READ_ANALYZED_MOVEMENTS_TOOL_SPEC, build_tool_registry

ANALYST_SYSTEM_PROMPT = """
Eres un asesor financiero personal experto, cercano y claro.
Tu lector NO tiene formación financiera: habla en español sencillo, sin jerga,
y traduce cada idea a una acción concreta de día a día (apps del móvil, límites
semanales, hábitos de compra, recordatorios).

Debes basarte SOLO en los movimientos que obtengas con la tool
`read_analyzed_movements` (fecha, importe, categoría, nivel de necesidad).
No inventes cifras. Si calculas un impacto, muestra la cuenta en euros.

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

ANALYST_USER_PROMPT = (
    "Analiza mi histórico de gastos con la tool disponible y genera el informe "
    "completo en tres bloques para mejorar mi capacidad de ahorro."
)


class Analyst:
    """Advisor agent that loads TinyDB movements via tool and writes a savings report."""

    def __init__(
        self,
        *,
        llm: OpenRouterClient | Any | None = None,
        db: ExpenseDB | None = None,
        model: str | None = None,
    ) -> None:
        self.db = db
        self.model = model or OPENROUTER_ANALYST_MODEL
        self.llm = llm or OpenRouterClient(model=self.model, timeout=180.0)
        registry = build_tool_registry(db=self.db)
        self.agent = Agent(
            llm=self.llm,
            tools={"read_analyzed_movements": registry["read_analyzed_movements"]},
            tool_specs=[READ_ANALYZED_MOVEMENTS_TOOL_SPEC],
            system_prompt=ANALYST_SYSTEM_PROMPT,
            max_iterations=6,
            max_tool_calls=4,
        )

    def run(self, user_message: str | None = None) -> dict[str, Any]:
        """Run the advisor loop and return the structured report payload."""
        print("analyst_model", self.model)
        report = self.agent.run(user_message or ANALYST_USER_PROMPT)
        payload = {
            "model": self.model,
            "report": report,
            "sections": _split_sections(report),
        }
        print("analyst_report_chars", len(report or ""))
        return payload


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
        # Drop the heading line for cleaner UI rendering.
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
