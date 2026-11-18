# Fase 2: FastAPI metrics API + expense dashboard

Objective: Expose categorized movements and aggregate metrics via FastAPI, and ship a React/Vite/Tailwind dashboard (dark default, light toggle) with category spend share, monthly average vs November peak, and transaction list. Verify with `pnpm build`.
Branch: `feature/fase-2-dashboard`
Delivery: ask-on-risk → feature-branch-chain (user: all on this branch)
Test runner: `docker compose --profile test run --rm backend-test`; frontend `pnpm build` via Docker frontend build target

## Specs

- S1: "Importación de la capa de datos y agentes construidos en la Fase 1." + "Endpoints para listar movimientos categorizados y obtener métricas agregadas (porcentajes por categoría y promedio mensual de los últimos meses)." (`src/main.py`)
- S2: "Interfaz construida con React, Vite, Tailwind CSS y gestionada con `pnpm`." + "Tema oscuro (**Dark Mode**) activo por defecto con conmutador a modo claro (**Light Mode**)."
- S3: "Visualización de porcentajes de gasto por categoría, comparativa del promedio mensual frente al pico de noviembre y listado detallado de transacciones."
- S4: "Verificación obligatoria del empaquetado mediante `pnpm build`."

## Tasks

- T1 — S1 — route: inline — status: done — commit: f033b5e
- T2 — S2+S3 — route: inline — status: done — commit: b9b65b6
- T3 — S4 — route: inline — status: done — commit: b9b65b6 (pnpm build verified in Docker)

## Log

- L1: Ahora quiero que hagamos un dashboard donde yo pueda tener indicadores sobre mis gastos y poder visualizar las distintas categorías y cuáles acumulan más consumos. Sigue README.md:123-131
- L2: Metrics: expense = amount < 0 (abs). Category % of total expenses. Monthly avg over months with data excluding peak month comparison vs November total expenses.
- L3: Backend endpoints: GET /api/movements, GET /api/metrics, POST /api/ingest. Frontend brand: Ledger. Authored diff > ~400 lines → ask-on-risk chain strategy before commits.
