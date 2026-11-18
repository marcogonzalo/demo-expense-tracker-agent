"""API/UI presentation helpers that expand coded dictionaries onto records."""

from __future__ import annotations

from typing import Any

from src.config import NECESSITY_SCALE, expand_necessity


def enrich_movement(row: dict[str, Any]) -> dict[str, Any]:
    """Copy a movement and attach necessity label/description/tone/color from code."""
    enriched = dict(row)
    expansion = expand_necessity(row.get("necessity_level"))
    if expansion:
        enriched.update(expansion)
    return enriched


def necessity_scale_payload() -> dict[str, Any]:
    """Serialize NECESSITY_SCALE for the frontend."""
    return {
        "levels": [
            {
                "level": level,
                **meta,
            }
            for level, meta in NECESSITY_SCALE.items()
        ]
    }
