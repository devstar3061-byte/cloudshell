# FLOWFORGE AI — Fábrica Agéntica de Automatización

Plataforma empresarial transversal que transforma procedimientos manuales y archivos de ejemplo (Excel/CSV) en automatizaciones ejecutables, probadas, gobernadas y reutilizables mediante un sistema multiagente.

> Proyecto desarrollado para el **Hackathon de Google Cloud** (`telefonica26mad-306` · `europe-west1`), estructurado bajo la arquitectura SDD de 7 capas.

## Requisitos y Documentación Principal
- **Requisitos del proyecto:** [inputs/CHALLENGE_BRIEF.md](inputs/CHALLENGE_BRIEF.md)
- **Discovery y decisiones `/grill-me`:** [docs/DISCOVERY.md](docs/DISCOVERY.md)
- **Mapa compacto para agentes:** [AGENTS.md](AGENTS.md)
- **Estado actual del proyecto:** [PROJECT_STATUS.md](PROJECT_STATUS.md)
- **Topología canónica:** [docs/llms.txt](docs/llms.txt)

## Presentación y Demo Interactiva (Sin servidor)
- **Presentación del Hackathon (8 diapositivas + notas):** [docs/presentacion-hackathon.html](docs/presentacion-hackathon.html)
- **Demo práctica con los 3 Excels sintéticos:** [docs/demo-presentacion.html](docs/demo-presentacion.html)
- **Guion de demostración (3 min):** [docs/demo.md](docs/demo.md)

## Estructura del Repositorio (7 Capas)
- **Capa 1 (Router y Estado):** `AGENTS.md`, `PROJECT_STATUS.md`, `agent-config.example.json`, `.gitignore`
- **Capa 2 (Gobernanza del Entorno):** `.agents/rules/` (solo lectura), `.agents/hooks/`
- **Capa 3 (Herramientas SDD):** `.agents/skills/spec-ledger/`, `.agents/agents/spec-reviewer.md`
- **Capa 4 (Intención y Documentación):** `docs/` (`DISCOVERY.md`, `llms.txt`, `architecture.md`, `agents.md`, `skills.md`, `security.md`, `deployment.md`, `demo.md`, `limitations.md`, `design/`)
- **Capa 5 (Pruebas):** `src/skills/*/tests/` y `src/backend/tests/` (`pytest`)
- **Capa 6 (Entradas y Conocimiento):** `inputs/CHALLENGE_BRIEF.md`, `inputs/flowforge-examples/`, `knowledge/` (`catalog.md`, `patterns/`, `workflows/`, `memory/`)
- **Capa 7 (Ejecución):** `src/agents/`, `src/skills/`, `src/backend/`, `src/frontend/`, `infra/`

## Ejecución Local Rápida
1. **Pruebas automatizadas (`pytest`, 8/8):**
   ```bash
   PYTHONPATH=.:src/backend src/backend/.venv/bin/pytest src/backend/tests src/skills -v
   ```
2. **Backend (FastAPI en puerto 8000):**
   ```bash
   cd src/backend
   PYTHONPATH=../.. .venv/bin/uvicorn app.main:app --reload --port 8000
   ```
3. **Frontend (React + Vite en puerto 5173):**
   ```bash
   cd src/frontend
   npm run dev
   ```

Consulta [docs/deployment.md](docs/deployment.md) para el despliegue en Google Cloud Run y la activación de Vertex AI / ADC.
