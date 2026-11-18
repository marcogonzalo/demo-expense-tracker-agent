"""Tests for the Jev Decisions API client."""

from __future__ import annotations

import unittest
from unittest.mock import MagicMock, patch

from src.decisions import ChoiceResult, DecisionsClient, categorize_movement


class TestDecisionsClient(unittest.TestCase):
    def test_choose_posts_choice_question(self) -> None:
        mock_response = MagicMock()
        mock_response.raise_for_status.return_value = None
        mock_response.json.return_value = {
            "answers": {
                "category": {
                    "type": "choice",
                    "choice": "Transporte",
                    "confidence": 0.91,
                    "probabilities": {"Transporte": 0.91, "Ocio": 0.09},
                }
            }
        }

        with patch("src.decisions.httpx.Client") as client_cls:
            client = client_cls.return_value.__enter__.return_value
            client.post.return_value = mock_response
            decisions = DecisionsClient(api_key="test-key", model="typesafe/jev-1.14")
            result = decisions.choose(
                {"concept": "Abono transporte / metro", "amount": -12.5},
                question_name="category",
                instructions="Pick a category",
                criteria={"Transporte": "Transit", "Ocio": "Leisure"},
            )

        self.assertEqual(result.choice, "Transporte")
        self.assertAlmostEqual(result.confidence, 0.91)
        payload = client.post.call_args.kwargs["json"]
        self.assertEqual(payload["model"], "typesafe/jev-1.14")
        self.assertEqual(payload["questions"]["category"]["type"], "choice")
        self.assertIn("Transporte", payload["questions"]["category"]["criteria"])

    def test_missing_api_key_raises(self) -> None:
        with self.assertRaises(ValueError):
            DecisionsClient(api_key="")


class TestCategorizeMovement(unittest.TestCase):
    def test_categorize_uses_closed_category_set(self) -> None:
        fake = MagicMock()
        fake.choose.return_value = ChoiceResult(
            choice="Vivienda",
            confidence=0.99,
            probabilities={"Vivienda": 0.99},
        )
        result = categorize_movement(
            date="2026-06-02",
            concept="Alquiler habitación",
            amount=-700.0,
            client=fake,
        )
        self.assertEqual(result.choice, "Vivienda")
        kwargs = fake.choose.call_args.kwargs
        self.assertEqual(kwargs["question_name"], "category")
        self.assertIn("Vivienda", kwargs["criteria"])
        self.assertIn("Ingresos", kwargs["criteria"])
        state = fake.choose.call_args.args[0]
        self.assertEqual(state["sign"], "expense")


if __name__ == "__main__":
    unittest.main()
