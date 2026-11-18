"""Tests for the Fase 1 CSV -> Jev -> TinyDB ingester pipeline."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock

from src.agents.ingester import Ingester
from src.db import ExpenseDB, movement_id
from src.decisions import ChoiceResult


class TestIngester(unittest.TestCase):
    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory()
        self.workdir = Path(self._tmpdir.name).resolve()
        (self.workdir / "expenses_log.csv").write_text(
            "date,concept,amount\n"
            "2026-06-01,Nómina mensual,+1350.00\n"
            "2026-06-02,Alquiler habitación,-700.00\n",
            encoding="utf-8",
        )
        self.db = ExpenseDB(self.workdir / "db.json")
        self.decisions = MagicMock()
        self.decisions.choose.side_effect = [
            ChoiceResult("Ingresos", 0.99, {"Ingresos": 0.99}),
            ChoiceResult("Vivienda", 0.98, {"Vivienda": 0.98}),
        ]
        # categorize_movement uses client.choose; patch via DecisionsClient-like mock
        self.decisions_client = MagicMock()
        self.decisions_client.choose.side_effect = [
            ChoiceResult("Ingresos", 0.99, {"Ingresos": 0.99}),
            ChoiceResult("Vivienda", 0.98, {"Vivienda": 0.98}),
        ]

    def tearDown(self) -> None:
        self.db.close()
        self._tmpdir.cleanup()

    def test_run_classifies_and_persists_idempotently(self) -> None:
        ingester = Ingester(
            decisions=self.decisions_client,
            db=self.db,
            workdir=self.workdir,
        )
        first = ingester.run("expenses_log.csv")
        self.assertEqual(first["total"], 2)
        self.assertEqual(first["created"], 2)
        self.assertEqual(first["updated"], 0)
        self.assertEqual(self.db.count(), 2)

        # Second import must not duplicate rows.
        self.decisions_client.choose.side_effect = [
            ChoiceResult("Ingresos", 1.0, {"Ingresos": 1.0}),
            ChoiceResult("Vivienda", 1.0, {"Vivienda": 1.0}),
        ]
        second = ingester.run("expenses_log.csv")
        self.assertEqual(second["created"], 0)
        self.assertEqual(second["updated"], 2)
        self.assertEqual(self.db.count(), 2)

        nomina = self.db.get_by_id(movement_id("2026-06-01", "Nómina mensual", 1350.0))
        assert nomina is not None
        self.assertEqual(nomina["category"], "Ingresos")


if __name__ == "__main__":
    unittest.main()
