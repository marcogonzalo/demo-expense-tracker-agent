"""Application configuration loaded from environment variables."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

WORKDIR = Path(os.getenv("WORKDIR", "/data")).resolve()
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "")
OPENROUTER_BASE_URL = os.getenv(
    "OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1"
).rstrip("/")
OPENROUTER_CHAT_MODEL = os.getenv(
    "OPENROUTER_CHAT_MODEL", "google/gemini-2.5-flash"
)
# deepseek/deepseek-r1 was retired on OpenRouter; use the current R1 snapshot.
OPENROUTER_ANALYST_MODEL = os.getenv(
    "OPENROUTER_ANALYST_MODEL", "deepseek/deepseek-r1-0528"
)
OPENROUTER_DECISIONS_URL = os.getenv(
    "OPENROUTER_DECISIONS_URL", "https://openrouter.ai/api/alpha/decisions"
)
JEV_MODEL = os.getenv("JEV_MODEL", "typesafe/jev-1.14")
DB_PATH = Path(os.getenv("DB_PATH", str(WORKDIR / "db.json"))).resolve()

APP_NAME = "Demo Expense Tracker Agent"
APP_VERSION = "0.1.0"

# Closed category set for Jev Choice (keys are ASCII-stable labels).
EXPENSE_CATEGORIES: dict[str, str] = {
    "Vivienda": "Rent, mortgage, housing fees, or room lodging.",
    "Servicios": "Utilities and recurring services such as phone, internet, water, or electricity.",
    "Alimentacion": "Groceries and supermarket food purchases for home.",
    "Transporte": "Public transit, fuel, parking, or commuting tickets.",
    "Ocio": "Restaurants, cafes, bars, cinema, concerts, and leisure outings.",
    "Compras": "Retail goods such as clothes, electronics, or gadgets.",
    "Ingresos": "Salary, refunds, transfers received, or other money in.",
    "Otros": "Anything that does not clearly fit the other categories.",
}

# Ordered necessity scale for Jev Score (1 = most necessary, 5 = least).
# Descriptions are injected into Decisions API criteria; UI expands label/tone/color.
NECESSITY_SCALE: dict[int, dict[str, str]] = {
    1: {
        "label": "Indispensable",
        "description": (
            "Non-negotiable survival or housing cost: rent, mortgage, "
            "critical medicine, or equivalent fixed shelter obligation."
        ),
        "tone": "justified",
        "color": "#6dffb0",
    },
    2: {
        "label": "Necessary",
        "description": (
            "Recurring essential living cost: basic groceries, utilities, "
            "commute tickets, or phone/internet required for daily life."
        ),
        "tone": "justified",
        "color": "#7dd3a7",
    },
    3: {
        "label": "Useful",
        "description": (
            "Helpful but not critical: modest comforts, small shared meals, "
            "or practical items that improve life without being urgent."
        ),
        "tone": "borderline",
        "color": "#e6c35c",
    },
    4: {
        "label": "Dispensable",
        "description": (
            "Optional leisure that could wait: restaurants, bars, cinema, "
            "concerts, or entertainment beyond basic social needs."
        ),
        "tone": "excessive",
        "color": "#ff9f6b",
    },
    5: {
        "label": "Innecesario",
        "description": (
            "Impulse or prestige purchase with weak need: gadgets, fashion "
            "splurges, or campaign-week shopping that digs into savings."
        ),
        "tone": "excessive",
        "color": "#ff7a59",
    },
}


def necessity_criteria() -> list[str]:
    """Return ordered Score criteria strings for levels 1..5."""
    return [NECESSITY_SCALE[level]["description"] for level in range(1, 6)]


def expand_necessity(level: int | None) -> dict[str, str] | None:
    """Expand a stored necessity_level using the in-code scale dictionary."""
    if level is None:
        return None
    try:
        key = int(level)
    except (TypeError, ValueError):
        return None
    meta = NECESSITY_SCALE.get(key)
    if meta is None:
        return None
    return {
        "necessity_level": key,
        "necessity_label": meta["label"],
        "necessity_description": meta["description"],
        "necessity_tone": meta["tone"],
        "necessity_color": meta["color"],
    }
