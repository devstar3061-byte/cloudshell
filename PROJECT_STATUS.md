# FLOWFORGE AI — Estado del Proyecto

## Fase actual
- **MVP Completo + Agente Multiagente Desplegado EN VIVO en Vertex AI Agent Engine y Gemini Enterprise**

## Despliegue en Vivo (Google Cloud)
- **Vertex AI Agent Engine (`europe-west1`):** `projects/1055367870199/locations/europe-west1/reasoningEngines/6565229009427234816`
- **Gemini Enterprise App (`global`):** `projects/1055367870199/locations/global/collections/default_collection/engines/flowforge-ai_1797431904659/assistants/default_assistant/agents/17047153427432126072`
- **Subagentes ADK activos dentro de `flowforge_orchestrator`:** `discovery_agent`, `architect_agent`, `developer_agent`, `testing_agent`, `governance_agent`.

## Decisiones arquitectónicas
- **Integración con `thelook-starter-kit`:** Todo el código reside en `src/` (`src/backend/`, `src/frontend/`, `src/agents/`, `src/skills/`), la documentación en `docs/`, los ejemplos sintéticos en `inputs/flowforge-examples/` y el catálogo/memoria en `knowledge/`, respetando `.agents/rules/` como solo lectura.
- **GCP & Vertex AI:** Configurado para `telefonica26mad-306` en `europe-west1` (`agent-config.json`).
- **Transparencia:** Sin simulaciones ocultas; mientras no haya ADC activo en este entorno, `DiscoveryAgent` indica explícitamente `modo_inferencia: determinista_local`.

## Funcionalidades terminadas
- [x] **Fase 1 (Foundation):** `agent-config.json`, `knowledge/`, `inputs/flowforge-examples/` (3 Excels sintéticos + CSV + reglas), FastAPI + SQLite, React + Vite + Tailwind.
- [x] **Fase 2 (Skills Engine):** `excel_processor`, `data_validator`, `report_generator`, `workflow_executor`, `skill_discovery` con `SKILL.md` en español, scripts y pruebas.
- [x] **Fase 3 y 4 (Agentes y Workflows):** 5 agentes (`Discovery`, `Architect`, `Developer`, `Testing`, `Governance`), `FlowForgeOrchestrator` (`/teamwork`, `/run-workflow`), API REST completa, validaciones de seguridad y memoria evolutiva en `knowledge/memory/`.
- [x] **Fase 5 (Frontend):** 7 pantallas en español (`Dashboard`, `Automation Builder`, `Agent Workspace`, `Workflow Designer` con React Flow, `Testing Lab`, `Execution Center`, `Skills Library`).
- [x] **Fase 6 (Integración y Documentación):** Pruebas E2E reales (`pytest`) + `docs/*.md` en español + `docs/demo-presentacion.html`.

## Pruebas realizadas
- **Backend + Skills + ADK (`pytest`):** 12/12 tests superados (flujo E2E completo, 6 skills aprobadas incluyendo `coherence_guardian` semanal `0 9 * * 1`, resolución de alertas y wrapper `adk_app.py` con OAuth delegado).
- **Frontend (`npm run build`):** `tsc -b && vite build` sin errores (8 pantallas incluyendo panel `Coherence Guardian`).

## Bloqueos / Pendientes para Fase 7 (Despliegue GCP & Gemini Enterprise)
- Configurar cuenta activa y ADC (`gcloud auth login --update-adc`), desplegar `src/agents/adk_app.py` en **Vertex AI Agent Engine** y registrar el agente en **Gemini Enterprise** siguiendo [docs/gemini-enterprise.md](docs/gemini-enterprise.md).
