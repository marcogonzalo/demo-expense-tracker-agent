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

# Populated in later phases; kept here so the final project shape stays stable.
NECESSITY_SCALE: dict[int, dict[str, str]] = {}
