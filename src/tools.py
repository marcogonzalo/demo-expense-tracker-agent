"""Agent tools: confined filesystem helpers and CSV movement extraction."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Any

from src.config import WORKDIR
from src.db import ExpenseDB
from src.presentation import enrich_movement


class PathEscapeError(ValueError):
    """Raised when a requested path resolves outside WORKDIR."""


def resolve_workdir_path(path: str | Path, workdir: Path | None = None) -> Path:
    """Resolve ``path`` under WORKDIR and reject path-traversal escapes."""
    base = (workdir or WORKDIR).resolve()
    candidate = Path(path)

    # Absolute paths must still stay inside WORKDIR.
    if candidate.is_absolute():
        resolved = candidate.resolve()
    else:
        resolved = (base / candidate).resolve()

    print("workdir", base)
    print("resolved_path", resolved)

    try:
        resolved.relative_to(base)
    except ValueError as exc:
        raise PathEscapeError(
            f"Path escapes WORKDIR ({base}): {path}"
        ) from exc
    return resolved


def read_csv_movements(
    path: str = "expenses_log.csv",
    workdir: Path | None = None,
) -> list[dict[str, Any]]:
    """Read expense movements from a CSV confined to WORKDIR.

    Expected columns: date, concept, amount.
    Amount sign encodes direction: positive income, negative expense.
    """
    csv_path = resolve_workdir_path(path, workdir=workdir)
    if not csv_path.is_file():
        raise FileNotFoundError(f"CSV not found: {csv_path}")

    movements: list[dict[str, Any]] = []
    with csv_path.open(newline="", encoding="utf-8") as handle:
        reader = csv.DictReader(handle)
        required = {"date", "concept", "amount"}
        if reader.fieldnames is None or not required.issubset(set(reader.fieldnames)):
            raise ValueError(
                f"CSV must include columns {sorted(required)}, got {reader.fieldnames}"
            )
        for row in reader:
            amount_raw = (row.get("amount") or "").strip().replace(",", ".")
            if not amount_raw:
                continue
            movements.append(
                {
                    "date": (row.get("date") or "").strip(),
                    "concept": (row.get("concept") or "").strip(),
                    "amount": float(amount_raw),
                }
            )
    print("movements_count", len(movements))
    return movements


READ_CSV_TOOL_SPEC: dict[str, Any] = {
    "type": "function",
    "function": {
        "name": "read_csv_movements",
        "description": (
            "Read bank/expense movements from a CSV file inside WORKDIR. "
            "Returns a list of objects with date, concept, and amount."
        ),
        "parameters": {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "Relative path under WORKDIR, e.g. expenses_log.csv",
                }
            },
            "required": ["path"],
        },
    },
}


def read_analyzed_movements(db: ExpenseDB | None = None) -> list[dict[str, Any]]:
    """Extract all TinyDB movements with date, amount, category, and necessity.

    Used by the Fase 4 analyst as its analytical read tool.
    """
    store = db or ExpenseDB()
    owns_store = db is None
    try:
        rows = sorted(
            (enrich_movement(row) for row in store.list_movements()),
            key=lambda row: (str(row.get("date") or ""), str(row.get("concept") or "")),
        )
        compact: list[dict[str, Any]] = []
        for row in rows:
            compact.append(
                {
                    "date": row.get("date"),
                    "concept": row.get("concept"),
                    "amount": row.get("amount"),
                    "category": row.get("category"),
                    "necessity_level": row.get("necessity_level"),
                    "necessity_label": row.get("necessity_label"),
                }
            )
        print("analyzed_movements_count", len(compact))
        return compact
    finally:
        if owns_store:
            store.close()


READ_ANALYZED_MOVEMENTS_TOOL_SPEC: dict[str, Any] = {
    "type": "function",
    "function": {
        "name": "read_analyzed_movements",
        "description": (
            "Read every categorized movement from TinyDB including date, amount, "
            "category, and necessity level/label from Fase 3 evaluation."
        ),
        "parameters": {
            "type": "object",
            "properties": {},
            "additionalProperties": False,
        },
    },
}


def build_tool_registry(
    workdir: Path | None = None,
    db: ExpenseDB | None = None,
) -> dict[str, Any]:
    """Return callable tools bound to an optional WORKDIR/DB override."""

    def _read_csv_movements(path: str = "expenses_log.csv") -> list[dict[str, Any]]:
        return read_csv_movements(path=path, workdir=workdir)

    def _read_analyzed_movements() -> list[dict[str, Any]]:
        return read_analyzed_movements(db=db)

    return {
        "read_csv_movements": _read_csv_movements,
        "read_analyzed_movements": _read_analyzed_movements,
    }
