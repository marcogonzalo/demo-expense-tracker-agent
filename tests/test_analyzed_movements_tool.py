"""Tests for the Fase 4 analytical TinyDB read tool."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from src.db import ExpenseDB
from src.tools import read_analyzed_movements


class TestReadAnalyzedMovements(unittest.TestCase):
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
        self.db.update_necessity(mid, necessity_level=5, necessity_confidence=0.9)
        self.db.upsert_movement(
            date="2026-06-01",
            concept="Nómina mensual",
            amount=1350.0,
            category="Ingresos",
            category_confidence=1.0,
        )

    def tearDown(self) -> None:
        self.db.close()
        self._tmpdir.cleanup()

    def test_returns_date_amount_category_and_necessity(self) -> None:
        rows = read_analyzed_movements(db=self.db)
        self.assertEqual(len(rows), 2)
        smartwatch = next(r for r in rows if "Smartwatch" in str(r["concept"]))
        self.assertEqual(smartwatch["date"], "2026-11-28")
        self.assertEqual(smartwatch["amount"], -149.0)
        self.assertEqual(smartwatch["category"], "Compras")
        self.assertEqual(smartwatch["necessity_level"], 5)
        self.assertEqual(smartwatch["necessity_label"], "Innecesario")
        for key in ("date", "concept", "amount", "category", "necessity_level"):
            self.assertIn(key, smartwatch)


if __name__ == "__main__":
    unittest.main()
