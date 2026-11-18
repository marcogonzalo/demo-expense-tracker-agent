"""API tests for the Fase 4 advice endpoint."""

from __future__ import annotations

import unittest
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient

from src.llm import OpenRouterError
from src.main import app


class TestFase4Api(unittest.TestCase):
    def setUp(self) -> None:
        self.client = TestClient(app)

    def test_advice_endpoint_returns_analyst_payload(self) -> None:
        fake = MagicMock()
        fake.run.return_value = {
            "model": "deepseek/deepseek-r1-0528",
            "report": "## 1. Patrones\nOk\n\n## 2. Casos\nPico\n\n## 3. Acciones\nTope",
            "sections": {
                "patterns": "Ok",
                "anomalies": "Pico",
                "actions": "Tope",
            },
        }
        with patch("src.main.Analyst", return_value=fake):
            response = self.client.post("/api/advice")
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["model"], "deepseek/deepseek-r1-0528")
        self.assertEqual(payload["sections"]["actions"], "Tope")
        fake.run.assert_called_once_with()

    def test_advice_endpoint_maps_openrouter_error(self) -> None:
        fake = MagicMock()
        fake.run.side_effect = OpenRouterError(404, "model gone")
        with patch("src.main.Analyst", return_value=fake):
            response = self.client.post("/api/advice")
        self.assertEqual(response.status_code, 502)
        self.assertIn("model gone", response.json()["detail"])


if __name__ == "__main__":
    unittest.main()
