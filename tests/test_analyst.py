"""Tests for the Fase 4 System Two analyst advisor."""

from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock

from src.agents.analyst import ANALYST_SYSTEM_PROMPT, Analyst, _split_sections
from src.db import ExpenseDB


class TestAnalystPrompt(unittest.TestCase):
    def test_system_prompt_covers_expertise_and_beginner_day_to_day(self) -> None:
        prompt = ANALYST_SYSTEM_PROMPT.lower()
        self.assertIn("asesor financiero", prompt)
        self.assertIn("día a día", prompt)
        self.assertIn("sin jerga", prompt)
        self.assertIn("patrones de consumo identificados", prompt)
        self.assertIn("casos que exceden los patrones", prompt)
        self.assertIn("acciones sugeridas", prompt)


class TestSplitSections(unittest.TestCase):
    def test_splits_three_mandatory_blocks(self) -> None:
        report = """
## 1. Patrones de consumo identificados
Ahorro estable en verano.

## 2. Casos que exceden los patrones
Ráfaga de gadgets en noviembre.

## 3. Acciones sugeridas
Pon un tope semanal de ocio.
""".strip()
        sections = _split_sections(report)
        self.assertIn("verano", sections["patterns"])
        self.assertIn("gadgets", sections["anomalies"])
        self.assertIn("tope", sections["actions"])


class TestAnalystRun(unittest.TestCase):
    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory()
        self.db = ExpenseDB(Path(self._tmpdir.name) / "db.json")
        mid, _ = self.db.upsert_movement(
            date="2026-11-28",
            concept="Smartwatch Amazon",
            amount=-149.0,
            category="Compras",
            category_confidence=1.0,
        )
        self.db.update_necessity(mid, necessity_level=5, necessity_confidence=0.95)

    def tearDown(self) -> None:
        self.db.close()
        self._tmpdir.cleanup()

    def test_run_uses_tool_then_returns_report(self) -> None:
        llm = MagicMock()
        llm.chat.side_effect = [
            {
                "role": "assistant",
                "content": None,
                "tool_calls": [
                    {
                        "id": "call_1",
                        "type": "function",
                        "function": {
                            "name": "read_analyzed_movements",
                            "arguments": "{}",
                        },
                    }
                ],
            },
            {
                "role": "assistant",
                "content": (
                    "## 1. Patrones de consumo identificados\nBase estable.\n\n"
                    "## 2. Casos que exceden los patrones\nPico noviembre.\n\n"
                    "## 3. Acciones sugeridas\nLimita Compras a 50€/semana."
                ),
                "tool_calls": None,
            },
        ]
        analyst = Analyst(llm=llm, db=self.db, model="deepseek/deepseek-r1")
        result = analyst.run()

        self.assertIn("Limita Compras", result["report"])
        self.assertIn("semana", result["sections"]["actions"])
        self.assertEqual(result["model"], "deepseek/deepseek-r1")
        self.assertEqual(llm.chat.call_count, 2)
        # Tool result should have been fed back into the agent messages.
        tool_msgs = [m for m in analyst.agent.messages if m.get("role") == "tool"]
        self.assertEqual(len(tool_msgs), 1)
        payload = json.loads(tool_msgs[0]["content"])
        self.assertEqual(payload[0]["necessity_level"], 5)


if __name__ == "__main__":
    unittest.main()
