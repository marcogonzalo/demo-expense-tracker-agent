"""Tests for Jev Score necessity evaluation."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from src.agents.evaluator import Evaluator
from src.db import ExpenseDB
from src.decisions import DecisionsClient, ScoreResult, score_necessity


class TestScoreNecessity(unittest.TestCase):
    def test_score_posts_ordered_criteria_and_maps_level(self) -> None:
        mock_response = MagicMock()
        mock_response.raise_for_status.return_value = None
        mock_response.json.return_value = {
            "answers": {
                "necessity": {
                    "type": "score",
                    "score": 3.8,
                    "confidence": 0.88,
                    "probabilities": {"0": 0.0, "1": 0.0, "2": 0.05, "3": 0.15, "4": 0.8},
                }
            }
        }
        with patch("src.decisions.httpx.Client") as client_cls:
            client = client_cls.return_value.__enter__.return_value
            client.post.return_value = mock_response
            decisions = DecisionsClient(api_key="test-key")
            result = score_necessity(
                date="2026-11-28",
                concept="Smartwatch Amazon",
                amount=-149.0,
                category="Compras",
                client=decisions,
            )

        self.assertEqual(result.level, 5)
        self.assertAlmostEqual(result.score, 3.8)
        payload = client.post.call_args.kwargs["json"]
        self.assertEqual(payload["questions"]["necessity"]["type"], "score")
        self.assertEqual(len(payload["questions"]["necessity"]["criteria"]), 5)


class TestEvaluator(unittest.TestCase):
    def setUp(self) -> None:
        self._tmpdir = tempfile.TemporaryDirectory()
        self.db = ExpenseDB(Path(self._tmpdir.name) / "db.json")
        self.db.upsert_movement(
            date="2026-06-02",
            concept="Alquiler habitación",
            amount=-700.0,
            category="Vivienda",
            category_confidence=1.0,
        )
        self.db.upsert_movement(
            date="2026-06-01",
            concept="Nómina mensual",
            amount=1350.0,
            category="Ingresos",
            category_confidence=1.0,
        )
        self.db.upsert_movement(
            date="2026-11-28",
            concept="Smartwatch Amazon",
            amount=-149.0,
            category="Compras",
            category_confidence=1.0,
        )

    def tearDown(self) -> None:
        self.db.close()
        self._tmpdir.cleanup()

    def test_run_scores_only_expenses_and_persists_levels(self) -> None:
        decisions = MagicMock()
        decisions.score.side_effect = [
            ScoreResult(level=1, score=0.1, confidence=0.97, probabilities={"0": 0.9}),
            ScoreResult(level=5, score=3.9, confidence=0.91, probabilities={"4": 0.9}),
        ]
        evaluator = Evaluator(decisions=decisions, db=self.db)
        summary = evaluator.run()

        self.assertEqual(summary["expenses_total"], 2)
        self.assertEqual(summary["evaluated"], 2)
        rent = self.db.get_by_id(
            next(r["id"] for r in self.db.list_movements() if r["concept"].startswith("Alquiler"))
        )
        gadget = self.db.get_by_id(
            next(r["id"] for r in self.db.list_movements() if "Smartwatch" in r["concept"])
        )
        income = self.db.get_by_id(
            next(r["id"] for r in self.db.list_movements() if r["concept"].startswith("Nómina"))
        )
        assert rent is not None and gadget is not None and income is not None
        self.assertEqual(rent["necessity_level"], 1)
        self.assertEqual(gadget["necessity_level"], 5)
        self.assertNotIn("necessity_level", income)


if __name__ == "__main__":
    unittest.main()
