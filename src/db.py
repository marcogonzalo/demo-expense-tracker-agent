"""TinyDB persistence with deterministic idempotent movement keys."""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

from tinydb import Query, TinyDB

from src.config import DB_PATH


def movement_id(date: str, concept: str, amount: float) -> str:
    """Build a deterministic 24-char id from date, concept, and amount.

    Amount is normalized to two decimal places so re-imports stay stable.
    """
    payload = f"{date}|{concept}|{amount:.2f}"
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()[:24]


class ExpenseDB:
    """Thin TinyDB wrapper for categorized expense movements."""

    def __init__(self, path: Path | str | None = None) -> None:
        self.path = Path(path) if path is not None else DB_PATH
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self._db = TinyDB(self.path)

    def close(self) -> None:
        self._db.close()

    def upsert_movement(
        self,
        *,
        date: str,
        concept: str,
        amount: float,
        category: str,
        category_confidence: float,
        extra: dict[str, Any] | None = None,
    ) -> tuple[str, bool]:
        """Insert or update a movement by deterministic id.

        Returns ``(id, created)`` where ``created`` is True on first insert.
        """
        mid = movement_id(date, concept, amount)
        record: dict[str, Any] = {
            "id": mid,
            "date": date,
            "concept": concept,
            "amount": amount,
            "category": category,
            "category_confidence": category_confidence,
        }
        if extra:
            record.update(extra)

        Movement = Query()
        existing = self._db.get(Movement.id == mid)
        print("movement_id", mid)
        print("movement_exists", existing is not None)
        if existing is None:
            self._db.insert(record)
            return mid, True

        self._db.update(record, Movement.id == mid)
        return mid, False

    def get_by_id(self, mid: str) -> dict[str, Any] | None:
        Movement = Query()
        return self._db.get(Movement.id == mid)

    def list_movements(self) -> list[dict[str, Any]]:
        return list(self._db.all())

    def list_expenses(self) -> list[dict[str, Any]]:
        """Return expense movements only (negative amounts)."""
        return [row for row in self.list_movements() if float(row.get("amount") or 0) < 0]

    def update_necessity(
        self,
        mid: str,
        *,
        necessity_level: int,
        necessity_confidence: float,
    ) -> bool:
        """Patch necessity fields on an existing movement. Returns True if updated."""
        Movement = Query()
        updated = self._db.update(
            {
                "necessity_level": int(necessity_level),
                "necessity_confidence": float(necessity_confidence),
            },
            Movement.id == mid,
        )
        print("necessity_update_id", mid)
        print("necessity_update_count", len(updated))
        return len(updated) > 0

    def count(self) -> int:
        return len(self._db)
