# Fase 1: Ingester (OpenRouter + Agent Loop + Jev + TinyDB)

Objective: Build Phase 1 agent stack that reads CSV movements, classifies with Jev Choice, and persists idempotently in TinyDB.
Branch: `feature/fase-1-ingester`
Delivery: ask-on-risk
Test runner: `docker compose --profile test run --rm backend-test`

## Specs

- S1: "Cliente ligero conectado a OpenRouter." + "Clase `Agent` con memoria conversacional (`self.messages`) y ciclo base de interacción." (`src/llm.py`, `src/agent.py`)
- S2: "Tool de lectura de archivos CSV para extraer los movimientos y presentarlos al modelo." (`src/tools.py`)
- S3: "Confinamiento de directorio (`WORKDIR = /data`): Validación estricta de rutas resueltas. La suite de tests verifica intentos de Path Traversal incluyendo construcciones como `WORKDIR + '../'`, `../../etc/passwd` y rutas absolutas externas." + "Límite máximo de iteraciones del bucle (`max_iterations`) y límite de llamadas a tools por turno (`max_tool_calls`)."
- S4: "Categorización con Jev (`typesafe/jev-1.14`) vía Decisions API y primitiva Choice sobre un conjunto cerrado de categorías (`Vivienda`, `Servicios`, `Alimentación`, `Transporte`, `Ocio`, `Compras`, `Ingresos`, etc.)." + "Generación de clave unívoca determinista por movimiento para garantizar que múltiples ejecuciones de importación no dupliquen registros en TinyDB." (`src/db.py`, `src/decisions.py`, `src/agents/ingester.py`)

## Tasks

- T1 — S1 — route: inline — status: done — evidence: tests/test_llm.py + tests/test_agent.py green in Docker
- T2 — S2+S3(path) — route: inline — status: done — evidence: tests/test_tools.py green (traversal cases)
- T3 — S3(loop limits) — route: inline — status: done — evidence: MaxIterationsExceeded / MaxToolCallsExceeded tests green
- T4 — S4 — route: inline — status: done — evidence: tests/test_decisions.py + test_db.py + test_ingester.py green; coverage 94%

## Log

- L1: Vamos a desarrollar la fase 1 del proyecto con una conexión a OpenRouter y el Agent Loop del agente que consumirá las transacciones, clasificarlos con Jev y depositarlos en una base de datos. Sigue README.md:L107-L118
- L2: Deterministic movement id matches seed `data/db.json`: `sha256(f"{date}|{concept}|{amount:.2f}")[:24]`.
- L3: Category keys for Jev Choice (closed set): Vivienda, Servicios, Alimentacion, Transporte, Ocio, Compras, Ingresos, Otros.
- L4: Suite `docker compose --profile test run --rm backend-test` → 26 OK. Coverage `coverage run --source=src` → 94%.
