"""Tests for the Fase 4 System Two analyst advisor."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock

from src.agents.analyst import (
    ANALYST_SYSTEM_PROMPT,
    Analyst,
    _split_sections,
    build_analyst_dossier,
)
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


class TestBuildAnalystDossier(unittest.TestCase):
    def test_includes_baseline_and_november_spike(self) -> None:
        movements = [
            {
                "date": "2026-06-01",
                "concept": "Nómina mensual",
                "amount": 1350.0,
                "category": "Ingresos",
                "necessity_level": None,
            },
            {
                "date": "2026-06-02",
                "concept": "Alquiler",
                "amount": -700.0,
                "category": "Vivienda",
                "necessity_level": 1,
            },
            {
                "date": "2026-11-28",
                "concept": "Smartwatch Amazon",
                "amount": -149.0,
                "category": "Compras",
                "necessity_level": 5,
            },
        ]
        dossier = build_analyst_dossier(movements)
        self.assertIn("baseline_savings_eur=650.00", dossier)
        self.assertIn("november_last_week_level_4_5_total_eur=149.00", dossier)
        self.assertIn("Smartwatch Amazon", dossier)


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

    def test_run_reads_tool_data_then_asks_model_once(self) -> None:
        llm = MagicMock()
        llm.chat.return_value = {
            "role": "assistant",
            "content": (
                "## 1. Patrones de consumo identificados\nBase estable.\n\n"
                "## 2. Casos que exceden los patrones\nPico noviembre.\n\n"
                "## 3. Acciones sugeridas\nLimita Compras a 50€/semana."
            ),
            "tool_calls": None,
        }
        analyst = Analyst(llm=llm, db=self.db, model="deepseek/deepseek-r1-0528")
        result = analyst.run()

        self.assertIn("Limita Compras", result["report"])
        self.assertIn("semana", result["sections"]["actions"])
        self.assertEqual(result["model"], "deepseek/deepseek-r1-0528")
        self.assertEqual(result["movements_analyzed"], 1)
        self.assertEqual(llm.chat.call_count, 1)
        user_prompt = llm.chat.call_args.args[0][1]["content"]
        self.assertIn("Smartwatch Amazon", user_prompt)
        self.assertIn("read_analyzed_movements", user_prompt)


if __name__ == "__main__":
    unittest.main()
