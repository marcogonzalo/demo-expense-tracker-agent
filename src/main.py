"""FastAPI HTTP entrypoint for the expense tracker agent demo."""

from __future__ import annotations

from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from src.agents.analyst import Analyst
from src.agents.evaluator import Evaluator
from src.agents.ingester import Ingester
from src.config import APP_NAME, APP_VERSION, WORKDIR
from src.db import ExpenseDB
from src.llm import OpenRouterError
from src.metrics import compute_metrics
from src.presentation import enrich_movement, necessity_scale_payload

print("WORKDIR", WORKDIR)

app = FastAPI(title=APP_NAME, version=APP_VERSION)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict[str, str]:
    """Liveness probe used by Docker and local smoke checks."""
    return {"status": "ok", "service": APP_NAME, "version": APP_VERSION}


@app.get("/")
def root() -> dict[str, str]:
    """Minimal root so the HTTP surface exists from Fase 0 onward."""
    return {
        "message": "Expense tracker agent API",
        "docs": "/docs",
        "health": "/health",
        "movements": "/api/movements",
        "metrics": "/api/metrics",
        "necessity_scale": "/api/necessity-scale",
        "evaluate": "/api/evaluate",
        "advice": "/api/advice",
    }


@app.get("/api/movements")
def list_movements() -> dict[str, Any]:
    """List categorized movements persisted by the Fase 1 ingester."""
    db = ExpenseDB()
    try:
        items = sorted(
            (enrich_movement(row) for row in db.list_movements()),
            key=lambda row: (str(row.get("date") or ""), str(row.get("concept") or "")),
            reverse=True,
        )
        return {"count": len(items), "items": items}
    finally:
        db.close()


@app.get("/api/necessity-scale")
def get_necessity_scale() -> dict[str, Any]:
    """Expose the in-code necessity dictionary for UI expansion."""
    return necessity_scale_payload()


@app.get("/api/metrics")
def get_metrics() -> dict[str, Any]:
    """Return category spend shares and monthly average vs November peak."""
    db = ExpenseDB()
    try:
        movements = db.list_movements()
        return compute_metrics(movements)
    finally:
        db.close()


@app.post("/api/ingest")
def trigger_ingest(csv_path: str = "expenses_log.csv") -> dict[str, Any]:
    """Run the Fase 1 ingester pipeline (CSV -> Jev -> TinyDB)."""
    ingester = Ingester()
    return ingester.run(csv_path)


@app.post("/api/evaluate")
def trigger_evaluate(only_missing: bool = False) -> dict[str, Any]:
    """Run the Fase 3 evaluator (expenses -> Jev Score -> necessity_level)."""
    evaluator = Evaluator()
    return evaluator.run(only_missing=only_missing)


@app.post("/api/advice")
def trigger_advice() -> dict[str, Any]:
    """Run the Fase 4 analyst advisor (System Two savings report)."""
    try:
        analyst = Analyst()
        return analyst.run()
    except OpenRouterError as exc:
        raise HTTPException(
            status_code=502,
            detail=f"Advisor model call failed: {exc.message}",
        ) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
