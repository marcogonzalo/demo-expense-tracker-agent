"""Fase 1 ingester: read CSV, classify with Jev Choice, persist in TinyDB."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from src.db import ExpenseDB
from src.decisions import ChoiceResult, DecisionsClient, categorize_movement
from src.tools import read_csv_movements


class Ingester:
    """Pipeline agent that imports and categorizes expense movements."""

    def __init__(
        self,
        *,
        decisions: DecisionsClient | None = None,
        db: ExpenseDB | None = None,
        workdir: Path | None = None,
    ) -> None:
        self.decisions = decisions
        self.db = db or ExpenseDB()
        self.workdir = workdir

    def run(self, csv_path: str = "expenses_log.csv") -> dict[str, Any]:
        """Import movements from CSV, classify each with Jev, upsert into TinyDB."""
        movements = read_csv_movements(csv_path, workdir=self.workdir)
        created = 0
        updated = 0
        categorized: list[dict[str, Any]] = []

        for movement in movements:
            result = self._classify(movement)
            mid, was_created = self.db.upsert_movement(
                date=movement["date"],
                concept=movement["concept"],
                amount=movement["amount"],
                category=result.choice,
                category_confidence=result.confidence,
            )
            if was_created:
                created += 1
            else:
                updated += 1
            categorized.append(
                {
                    "id": mid,
                    "date": movement["date"],
                    "concept": movement["concept"],
                    "amount": movement["amount"],
                    "category": result.choice,
                    "category_confidence": result.confidence,
                }
            )

        summary = {
            "total": len(movements),
            "created": created,
            "updated": updated,
            "db_count": self.db.count(),
        }
        print("ingest_summary", summary)
        return summary

    def _classify(self, movement: dict[str, Any]) -> ChoiceResult:
        return categorize_movement(
            date=movement["date"],
            concept=movement["concept"],
            amount=movement["amount"],
            client=self.decisions,
        )


def main() -> None:
    """CLI entry: ``python -m src.agents.ingester``."""
    ingester = Ingester()
    summary = ingester.run("expenses_log.csv")
    print("summary", summary)


if __name__ == "__main__":
    main()
