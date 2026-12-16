# Arquitectura de FLOWFORGE AI

FLOWFORGE AI sigue una arquitectura modular integrada en el repositorio SDD `thelook-starter-kit`:

- **Frontend (`src/frontend/`):** React 18, TypeScript, Vite, Tailwind CSS, Lucide Icons y React Flow. Se comunica con el backend vía `/api/*`.
- **Backend (`src/backend/`):** FastAPI, Pydantic y SQLite (`data/flowforge.db`) para metadatos, ejecuciones y eventos reales de agentes.
- **Orquestación y Agentes (`src/agents/`):** `FlowForgeOrchestrator` coordina 5 agentes especializados (`Discovery`, `Architect`, `Developer`, `Testing`, `Governance`).
- **Motor de Skills (`src/skills/`):** Herramientas Python deterministas (`excel_processor`, `data_validator`, `report_generator`, `workflow_executor`, `skill_discovery`) con `SKILL.md`, `scripts/` y `tests/`.
- **Conocimiento (`knowledge/`):** Catálogo y memoria evolutiva en Markdown (`knowledge/memory/`), escrita únicamente tras aprobación y ejecución exitosa.
