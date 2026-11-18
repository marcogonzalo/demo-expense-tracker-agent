# Fase 3: Necessity evaluator (Jev Score)

Objective: Score each expense movement on a fixed 1–5 necessity scale via Jev Score, persist `necessity_level`, and expand labels from code in API/UI.
Branch: `feature/fase-3-evaluator`
Delivery: feature-branch-chain
Test runner: `docker compose --profile test run --rm backend-test`; frontend `pnpm build` via Docker when UI changes

## Specs

- S1: "Definición de una estructura de datos centralizada con los 5 niveles de necesidad (desde `1: Indispensable` hasta `5: Innecesario`), incluyendo etiqueta, descripción detallada y metadatos visuales." + "Esta estructura se inyecta dinámicamente en el prompt del agente y se reutiliza en la API/Frontend para expandir la información de cada etiqueta en la interfaz." (`src/config.py`)
- S2: "El evaluador lee los egresos en TinyDB, envía a Jev el estado del movimiento + la escala ordenada `NECESSITY_SCALE` y recibe un nivel tipado `1..5` (con probabilidad y confianza)." + "Actualiza cada registro con `necessity_level`. La UI/API expanden la etiqueta y la descripción a partir del diccionario en código (Jev no genera texto explicativo)." (`src/agents/evaluator.py`)

## Tasks

- T1 — S1 — route: inline — status: done — evidence: NECESSITY_SCALE + expand helpers; tests green
- T2 — S2 (Jev Score + evaluator + DB) — route: inline — status: done — evidence: evaluator + score tests green
- T3 — S1/S2 API+UI expansion — route: inline — status: done — evidence: /api/necessity-scale + enriched movements + UI; pnpm build OK

## Log

- L1: Quiero que implementes un agente que evalúe los movimientos y determine cuáles de ellos sí están justificados y cuáles han sido excesos o innecesarios. Sigue README.md:134-142
- L2: Jev Score criteria = ordered list of 5 descriptions; map rounded 0-based score to level 1..5.
