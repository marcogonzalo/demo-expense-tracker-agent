"""Aggregate expense metrics from categorized TinyDB movements."""

from __future__ import annotations

from collections import defaultdict
from typing import Any


def _month_key(date: str) -> str:
    """Return YYYY-MM from an ISO date string."""
    return date[:7]


def _is_expense(amount: float) -> bool:
    return amount < 0


def compute_metrics(movements: list[dict[str, Any]]) -> dict[str, Any]:
    """Build category percentages and monthly average vs November peak.

    Expenses use negative amounts; totals use absolute expense values.
    """
    category_totals: dict[str, float] = defaultdict(float)
    monthly_expense: dict[str, float] = defaultdict(float)
    monthly_income: dict[str, float] = defaultdict(float)

    for row in movements:
        amount = float(row.get("amount") or 0)
        category = str(row.get("category") or "Otros")
        date = str(row.get("date") or "")
        if not date:
            continue
        month = _month_key(date)
        if _is_expense(amount):
            spent = abs(amount)
            category_totals[category] += spent
            monthly_expense[month] += spent
        else:
            monthly_income[month] += amount

    total_expense = sum(category_totals.values())
    by_category = []
    for category, total in sorted(
        category_totals.items(), key=lambda item: item[1], reverse=True
    ):
        percentage = (total / total_expense * 100.0) if total_expense else 0.0
        by_category.append(
            {
                "category": category,
                "total": round(total, 2),
                "percentage": round(percentage, 2),
            }
        )

    months = sorted(set(monthly_expense) | set(monthly_income))
    monthly = [
        {
            "month": month,
            "expense_total": round(monthly_expense.get(month, 0.0), 2),
            "income_total": round(monthly_income.get(month, 0.0), 2),
        }
        for month in months
    ]

    november_keys = [m for m in months if m.endswith("-11")]
    november_month = november_keys[-1] if november_keys else None
    november_peak = (
        round(monthly_expense.get(november_month, 0.0), 2) if november_month else 0.0
    )

    baseline_months = [m for m in months if m != november_month and monthly_expense.get(m, 0) > 0]
    if baseline_months:
        monthly_average = round(
            sum(monthly_expense[m] for m in baseline_months) / len(baseline_months),
            2,
        )
    else:
        monthly_average = 0.0

    delta = round(november_peak - monthly_average, 2)
    delta_percentage = (
        round((delta / monthly_average) * 100.0, 2) if monthly_average else 0.0
    )

    return {
        "total_expense": round(total_expense, 2),
        "by_category": by_category,
        "monthly": monthly,
        "monthly_average": monthly_average,
        "november_peak": {
            "month": november_month,
            "expense_total": november_peak,
        },
        "comparison": {
            "delta": delta,
            "delta_percentage": delta_percentage,
            "label": (
                "November peak vs prior monthly average"
                if november_month
                else "No November data"
            ),
        },
    }
