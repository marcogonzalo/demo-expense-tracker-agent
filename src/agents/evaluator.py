"""Fase 3 evaluator: score expense necessity with Jev Score and persist levels."""

from __future__ import annotations

from typing import Any

from src.config import NECESSITY_SCALE, expand_necessity
from src.db import ExpenseDB
from src.decisions import DecisionsClient, ScoreResult, score_necessity


class Evaluator:
    """Pipeline agent that assigns necessity_level 1..5 to expense movements."""

    def __init__(
        self,
        *,
        decisions: DecisionsClient | None = None,
        db: ExpenseDB | None = None,
    ) -> None:
        self.decisions = decisions
        self.db = db or ExpenseDB()

    def run(self, *, only_missing: bool = False) -> dict[str, Any]:
        """Evaluate expenses in TinyDB and store necessity_level + confidence."""
        expenses = self.db.list_expenses()
        if only_missing:
            expenses = [row for row in expenses if row.get("necessity_level") is None]

        evaluated = 0
        skipped = 0
        results: list[dict[str, Any]] = []

        for row in expenses:
            mid = str(row.get("id") or "")
            if not mid:
                skipped += 1
                continue
            score = self._score(row)
            updated = self.db.update_necessity(
                mid,
                necessity_level=score.level,
                necessity_confidence=score.confidence,
            )
            if not updated:
                skipped += 1
                continue
            evaluated += 1
            expansion = expand_necessity(score.level) or {}
            results.append(
                {
                    "id": mid,
                    "date": row.get("date"),
                    "concept": row.get("concept"),
                    "amount": row.get("amount"),
                    "category": row.get("category"),
                    "necessity_level": score.level,
                    "necessity_confidence": score.confidence,
                    **{k: v for k, v in expansion.items() if k != "necessity_level"},
                }
            )

        summary = {
            "expenses_total": len(self.db.list_expenses()),
            "evaluated": evaluated,
            "skipped": skipped,
            "scale_levels": list(NECESSITY_SCALE.keys()),
            "items": results,
        }
        print("evaluate_summary", {k: summary[k] for k in ("expenses_total", "evaluated", "skipped")})
        return summary

    def _score(self, row: dict[str, Any]) -> ScoreResult:
        return score_necessity(
            date=str(row.get("date") or ""),
            concept=str(row.get("concept") or ""),
            amount=float(row.get("amount") or 0),
            category=str(row.get("category") or ""),
            client=self.decisions,
        )


def main() -> None:
    """CLI entry: ``python -m src.agents.evaluator``."""
    evaluator = Evaluator()
    summary = evaluator.run()
    print("summary", {k: summary[k] for k in ("expenses_total", "evaluated", "skipped")})


if __name__ == "__main__":
    main()
