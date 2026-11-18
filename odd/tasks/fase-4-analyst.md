# Fase 4: Financial analyst advisor (System 2)

Objective: Add an analytical read tool over TinyDB and an advisor agent that produces a 3-block savings report with beginner-friendly, day-to-day actions.
Branch: `feature/fase-4-analyst`
Delivery: feature-branch-chain
Test runner: `docker compose --profile test run --rm backend-test`; frontend `pnpm build` when UI changes

## Specs

- S1: "Extracción de todos los movimientos desde TinyDB incluyendo fecha, importe, categoría y nivel de necesidad asignado en la Fase 3."
- S2: "Generación de un informe estructurado en tres bloques: Patrones de consumo identificados; Casos que exceden los patrones; Acciones sugeridas."
- S3 (user prompt): "asesor financiero experto" + "consejos útiles y bien precisos" + "no tengo conocimientos financieros" + "aplicables al día a día"

## Tasks

- T1 — S1 — route: inline — status: done — evidence: read_analyzed_movements tool + tests
- T2 — S2+S3 — route: inline — status: done — evidence: analyst prompt/agent tests green
- T3 — API+UI — route: inline — status: done — evidence: POST /api/advice + AdvicePanel; pnpm build OK

## Log

- L1: Ahora, vamos a incorporar a un agente asesor que deberá realizar un análisis sobre el histórico de gastos y determinar qué acciones debería ejecutar para mejorar mi capacidad de ahorro. Sobre el prompt del agente: Quiero que se agente actúe como un asesor financiero experto y que me dejé consejos útiles y bien precisos con los que pueda comenzar a mejorar en mi ahorro. Debe tener en cuenta que no tengo conocimientos financieros y por tanto los consejos deben ser aplicables al día a día. Sigue README.md:145-154
- L2: Analyst model default `deepseek/deepseek-r1` (System Two). Report language: Spanish for end-user advice.
