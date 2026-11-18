"""Tests for aggregate expense metrics."""

from __future__ import annotations

import unittest

from src.metrics import compute_metrics


class TestComputeMetrics(unittest.TestCase):
    def test_category_percentages_use_expense_absolutes(self) -> None:
        movements = [
            {"date": "2026-06-01", "concept": "Nómina", "amount": 1350.0, "category": "Ingresos"},
            {"date": "2026-06-02", "concept": "Alquiler", "amount": -700.0, "category": "Vivienda"},
            {"date": "2026-06-03", "concept": "Metro", "amount": -100.0, "category": "Transporte"},
            {"date": "2026-06-04", "concept": "Cine", "amount": -200.0, "category": "Ocio"},
        ]
        metrics = compute_metrics(movements)
        self.assertEqual(metrics["total_expense"], 1000.0)
        by_cat = {row["category"]: row for row in metrics["by_category"]}
        self.assertEqual(by_cat["Vivienda"]["percentage"], 70.0)
        self.assertEqual(by_cat["Ocio"]["percentage"], 20.0)
        self.assertEqual(by_cat["Transporte"]["percentage"], 10.0)
        self.assertNotIn("Ingresos", by_cat)

    def test_november_peak_vs_prior_monthly_average(self) -> None:
        movements = [
            {"date": "2026-06-10", "concept": "A", "amount": -100.0, "category": "Ocio"},
            {"date": "2026-07-10", "concept": "B", "amount": -100.0, "category": "Ocio"},
            {"date": "2026-08-10", "concept": "C", "amount": -100.0, "category": "Ocio"},
            {"date": "2026-11-25", "concept": "Gadget", "amount": -400.0, "category": "Compras"},
        ]
        metrics = compute_metrics(movements)
        self.assertEqual(metrics["monthly_average"], 100.0)
        self.assertEqual(metrics["november_peak"]["month"], "2026-11")
        self.assertEqual(metrics["november_peak"]["expense_total"], 400.0)
        self.assertEqual(metrics["comparison"]["delta"], 300.0)
        self.assertEqual(metrics["comparison"]["delta_percentage"], 300.0)

    def test_empty_movements(self) -> None:
        metrics = compute_metrics([])
        self.assertEqual(metrics["total_expense"], 0.0)
        self.assertEqual(metrics["by_category"], [])
        self.assertEqual(metrics["monthly_average"], 0.0)


if __name__ == "__main__":
    unittest.main()
