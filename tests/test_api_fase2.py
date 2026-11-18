"""API tests for Fase 2 movements and metrics endpoints."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from src.db import ExpenseDB
from src.main import app


class TestFase2Api(unittest.TestCase):
    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory()
        self.db_path = Path(self._tmpdir.name) / "db.json"
        self.db = ExpenseDB(self.db_path)
        self.db.upsert_movement(
            date="2026-06-02",
            concept="Alquiler habitación",
            amount=-700.0,
            category="Vivienda",
            category_confidence=1.0,
        )
        self.db.upsert_movement(
            date="2026-11-28",
            concept="Smartwatch Amazon",
            amount=-149.0,
            category="Compras",
            category_confidence=1.0,
        )
        self.db.close()
        self._db_patch = patch("src.main.ExpenseDB", return_value=ExpenseDB(self.db_path))
        self._db_patch.start()
        self.client = TestClient(app)

    def tearDown(self) -> None:
        self._db_patch.stop()
        self._tmpdir.cleanup()

    def test_list_movements(self) -> None:
        response = self.client.get("/api/movements")
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["count"], 2)
        concepts = {row["concept"] for row in payload["items"]}
        self.assertIn("Alquiler habitación", concepts)

    def test_metrics_endpoint(self) -> None:
        response = self.client.get("/api/metrics")
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertIn("by_category", payload)
        self.assertIn("monthly_average", payload)
        self.assertIn("november_peak", payload)
        categories = [row["category"] for row in payload["by_category"]]
        self.assertTrue(set(categories) <= {"Vivienda", "Compras"})


if __name__ == "__main__":
    unittest.main()
