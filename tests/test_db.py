"""Tests for TinyDB idempotent persistence."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from src.db import ExpenseDB, movement_id


class TestMovementId(unittest.TestCase):
    def test_matches_seed_hash_format(self) -> None:
        # Verified against data/db.json seed records.
        self.assertEqual(
            movement_id("2026-06-01", "Nómina mensual", 1350.0),
            "1ee8c06f3a9c5311002fa5b1",
        )
        self.assertEqual(
            movement_id("2026-06-02", "Abono transporte / metro", -12.5),
            "350757b9256a1072e0e73ef1",
        )

    def test_amount_normalization_is_stable(self) -> None:
        a = movement_id("2026-06-04", "Supermercado Mercadona", -42.1)
        b = movement_id("2026-06-04", "Supermercado Mercadona", -42.10)
        self.assertEqual(a, b)


class TestExpenseDB(unittest.TestCase):
    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory()
        self.db_path = Path(self._tmpdir.name) / "db.json"
        self.db = ExpenseDB(self.db_path)

    def tearDown(self) -> None:
        self.db.close()
        self._tmpdir.cleanup()

    def test_upsert_creates_then_updates_without_duplicates(self) -> None:
        mid1, created1 = self.db.upsert_movement(
            date="2026-06-01",
            concept="Nómina mensual",
            amount=1350.0,
            category="Ingresos",
            category_confidence=0.95,
        )
        mid2, created2 = self.db.upsert_movement(
            date="2026-06-01",
            concept="Nómina mensual",
            amount=1350.0,
            category="Ingresos",
            category_confidence=0.99,
        )
        self.assertTrue(created1)
        self.assertFalse(created2)
        self.assertEqual(mid1, mid2)
        self.assertEqual(self.db.count(), 1)
        stored = self.db.get_by_id(mid1)
        assert stored is not None
        self.assertAlmostEqual(stored["category_confidence"], 0.99)

    def test_list_movements_returns_all(self) -> None:
        self.db.upsert_movement(
            date="2026-06-02",
            concept="Alquiler habitación",
            amount=-700.0,
            category="Vivienda",
            category_confidence=1.0,
        )
        self.db.upsert_movement(
            date="2026-06-03",
            concept="Teléfono e internet",
            amount=-60.0,
            category="Servicios",
            category_confidence=1.0,
        )
        self.assertEqual(len(self.db.list_movements()), 2)


if __name__ == "__main__":
    unittest.main()
