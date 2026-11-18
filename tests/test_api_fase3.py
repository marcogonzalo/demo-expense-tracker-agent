"""API tests for necessity scale expansion and evaluate endpoint wiring."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient

from src.db import ExpenseDB
from src.main import app


class TestFase3Api(unittest.TestCase):
    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory()
        self.db_path = Path(self._tmpdir.name) / "db.json"
        db = ExpenseDB(self.db_path)
        mid, _ = db.upsert_movement(
            date="2026-11-28",
            concept="Smartwatch Amazon",
            amount=-149.0,
            category="Compras",
            category_confidence=1.0,
        )
        db.update_necessity(mid, necessity_level=5, necessity_confidence=0.9)
        db.close()
        self._db_patch = patch("src.main.ExpenseDB", return_value=ExpenseDB(self.db_path))
        self._db_patch.start()
        self.client = TestClient(app)

    def tearDown(self) -> None:
        self._db_patch.stop()
        self._tmpdir.cleanup()

    def test_necessity_scale_endpoint(self) -> None:
        response = self.client.get("/api/necessity-scale")
        self.assertEqual(response.status_code, 200)
        levels = response.json()["levels"]
        self.assertEqual(len(levels), 5)
        self.assertEqual(levels[0]["label"], "Indispensable")
        self.assertEqual(levels[-1]["label"], "Innecesario")

    def test_movements_expand_necessity_from_code(self) -> None:
        response = self.client.get("/api/movements")
        self.assertEqual(response.status_code, 200)
        item = response.json()["items"][0]
        self.assertEqual(item["necessity_level"], 5)
        self.assertEqual(item["necessity_label"], "Innecesario")
        self.assertEqual(item["necessity_tone"], "excessive")
        self.assertTrue(item["necessity_description"])

    def test_evaluate_endpoint_uses_evaluator(self) -> None:
        fake = MagicMock()
        fake.run.return_value = {"evaluated": 1, "skipped": 0, "expenses_total": 1, "items": []}
        with patch("src.main.Evaluator", return_value=fake):
            response = self.client.post("/api/evaluate")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["evaluated"], 1)
        fake.run.assert_called_once_with(only_missing=False)


if __name__ == "__main__":
    unittest.main()
