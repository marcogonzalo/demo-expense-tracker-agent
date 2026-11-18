"""OpenRouter Decisions API client for Jev typed classification."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import httpx

from src.config import (
    EXPENSE_CATEGORIES,
    JEV_MODEL,
    OPENROUTER_API_KEY,
    OPENROUTER_DECISIONS_URL,
    necessity_criteria,
)


@dataclass(frozen=True)
class ChoiceResult:
    """Typed Choice answer from a Decisions model."""

    choice: str
    confidence: float
    probabilities: dict[str, float]


@dataclass(frozen=True)
class ScoreResult:
    """Typed Score answer mapped onto an ordered integer level."""

    level: int
    score: float
    confidence: float
    probabilities: dict[str, float]


class DecisionsClient:
    """Client for POST /api/alpha/decisions (Jev Choice / Score / Noul)."""

    def __init__(
        self,
        api_key: str | None = None,
        model: str | None = None,
        decisions_url: str | None = None,
        timeout: float = 60.0,
    ) -> None:
        key = api_key if api_key is not None else OPENROUTER_API_KEY
        if not key:
            raise ValueError("OPENROUTER_API_KEY is required")
        self.api_key = key
        self.model = model or JEV_MODEL
        self.decisions_url = decisions_url or OPENROUTER_DECISIONS_URL
        self.timeout = timeout

    def choose(
        self,
        state: dict[str, Any],
        *,
        question_name: str,
        instructions: str,
        criteria: dict[str, str],
        model: str | None = None,
    ) -> ChoiceResult:
        """Ask a Choice question and return the selected label."""
        payload = {
            "model": model or self.model,
            "state": state,
            "questions": {
                question_name: {
                    "type": "choice",
                    "instructions": instructions,
                    "criteria": criteria,
                }
            },
        }
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        print("decisions_url", self.decisions_url)
        print("decisions_model", payload["model"])
        with httpx.Client(timeout=self.timeout) as client:
            response = client.post(self.decisions_url, headers=headers, json=payload)
            response.raise_for_status()
            body = response.json()

        answer = body["answers"][question_name]
        if answer.get("type") != "choice":
            raise ValueError(f"Expected choice answer, got: {answer}")
        return ChoiceResult(
            choice=str(answer["choice"]),
            confidence=float(answer.get("confidence") or 0.0),
            probabilities={
                str(k): float(v) for k, v in (answer.get("probabilities") or {}).items()
            },
        )

    def score(
        self,
        state: dict[str, Any],
        *,
        question_name: str,
        instructions: str,
        criteria: list[str],
        model: str | None = None,
    ) -> ScoreResult:
        """Ask a Score question and map the weighted position to a 1-based level."""
        if not criteria:
            raise ValueError("Score criteria must be a non-empty ordered list")
        payload = {
            "model": model or self.model,
            "state": state,
            "questions": {
                question_name: {
                    "type": "score",
                    "instructions": instructions,
                    "criteria": criteria,
                }
            },
        }
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        print("decisions_url", self.decisions_url)
        print("decisions_model", payload["model"])
        with httpx.Client(timeout=self.timeout) as client:
            response = client.post(self.decisions_url, headers=headers, json=payload)
            response.raise_for_status()
            body = response.json()

        answer = body["answers"][question_name]
        if answer.get("type") != "score":
            raise ValueError(f"Expected score answer, got: {answer}")

        raw_score = float(answer.get("score") or 0.0)
        # Decisions Score uses 0-based positions across criteria.
        level = int(round(raw_score)) + 1
        level = max(1, min(len(criteria), level))
        return ScoreResult(
            level=level,
            score=raw_score,
            confidence=float(answer.get("confidence") or 0.0),
            probabilities={
                str(k): float(v) for k, v in (answer.get("probabilities") or {}).items()
            },
        )


def categorize_movement(
    *,
    date: str,
    concept: str,
    amount: float,
    client: DecisionsClient | None = None,
) -> ChoiceResult:
    """Classify one movement into the closed expense category set via Jev Choice."""
    decisions = client or DecisionsClient()
    state = {
        "date": date,
        "concept": concept,
        "amount": amount,
        "sign": "income" if amount >= 0 else "expense",
    }
    return decisions.choose(
        state,
        question_name="category",
        instructions=(
            "Which expense category best fits this bank movement? "
            "Use Ingresos for money received (positive amount). "
            "Use the most specific matching expense category otherwise."
        ),
        criteria=EXPENSE_CATEGORIES,
    )


def score_necessity(
    *,
    date: str,
    concept: str,
    amount: float,
    category: str | None = None,
    client: DecisionsClient | None = None,
) -> ScoreResult:
    """Score how necessary an expense is on the closed 1..5 NECESSITY_SCALE."""
    decisions = client or DecisionsClient()
    state = {
        "date": date,
        "concept": concept,
        "amount": amount,
        "category": category or "",
        "sign": "income" if amount >= 0 else "expense",
    }
    return decisions.score(
        state,
        question_name="necessity",
        instructions=(
            "How necessary is this expense for a person with a modest salary? "
            "Use the ordered scale from indispensable living costs (lowest index) "
            "to unnecessary impulse purchases (highest index)."
        ),
        criteria=necessity_criteria(),
    )
