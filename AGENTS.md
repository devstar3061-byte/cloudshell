# Mapa del Espacio de Trabajo FLOWFORGE AI (`AGENTS.md`)

> **Rol:** Mapa compacto (router) del proyecto **FLOWFORGE AI** bajo arquitectura SDD de 7 capas. Su propósito es reducir contexto y consumo de tokens apuntando a los archivos exactos de requisitos, agentes, skills, reglas y documentación.

## 1. Protocolo de Inicio de Sesión
Al iniciar una sesión, leer en este orden:
1. `PROJECT_STATUS.md` (fase actual, pruebas ejecutadas, bloqueos pendientes).
2. `inputs/CHALLENGE_BRIEF.md` (requisitos oficiales, caso MVP y criterios de aceptación).
3. `docs/llms.txt` (topología del sistema, endpoints API y límites de seguridad).
4. `agent-config.json` (copiado desde `agent-config.example.json`, excluido en `.gitignore`).

## 2. Arquitectura del Proyecto (7 Capas)
- **Capa 1 (Router):** `AGENTS.md`, `PROJECT_STATUS.md`, `agent-config.example.json`, `.gitignore`
- **Capa 2 (Gobernanza SDD):** `.agents/rules/` (reglas de solo lectura), `.agents/hooks/`
- **Capa 3 (Utilidades SDD):** `.agents/skills/spec-ledger/`, `.agents/agents/spec-reviewer.md`
- **Capa 4 (Contexto y Docs):** `docs/DISCOVERY.md`, `docs/llms.txt`, `docs/architecture.md`, `docs/agents.md`, `docs/skills.md`, `docs/security.md`, `docs/deployment.md`, `docs/demo.md`, `docs/limitations.md`
- **Capa 5 (Verificación):** `src/skills/*/tests/` y `src/backend/tests/` (`pytest`)
- **Capa 6 (Conocimiento y Entradas):** `inputs/CHALLENGE_BRIEF.md`, `inputs/flowforge-examples/`, `knowledge/` (`catalog.md`, `patterns/`, `workflows/`, `memory/`)
- **Capa 7 (Aplicación):** `src/agents/`, `src/skills/`, `src/backend/`, `src/frontend/`, `infra/`

## 3. Agentes Disponibles (`src/agents/`)
- `FlowForgeOrchestrator` (`orchestrator.py`): coordina `/teamwork` y `/run-workflow`.
- `DiscoveryAgent`, `ArchitectAgent`, `DeveloperAgent`, `TestingAgent`, `GovernanceAgent` (`specialists.py`, esquemas Pydantic en `schemas.py`).
- `adk_app.py`: wrapper `google-adk` (`build_adk_agent`, herramientas deterministas y lectura de token OAuth delegado) listo para desplegar en **Vertex AI Agent Engine** y registrar en **Gemini Enterprise** (ver `docs/gemini-enterprise.md`).

## 4. Skills Reutilizables (`src/skills/`)
- `excel_processor`: lectura, consolidación, deduplicación por clave y exportación `.xlsx`.
- `data_validator`: validación de obligatoriedad, rangos numéricos y catálogos permitidos.
- `report_generator`: generación de informes Markdown y libros Excel de errores/duplicados.
- `workflow_executor`: ejecución controlada exclusiva de skills preaprobadas.
- `skill_discovery`: búsqueda y selección de skills a partir de sus fichas `SKILL.md`.
- `coherence_guardian`: auditoría semanal (Lunes 09:00 `0 9 * * 1`) de coherencia de workflows y datos con auto-reparación segura y alertas de confirmación humana.

## 5. Reglas Críticas de Desarrollo y Seguridad
- **Sin simulaciones:** no inventar métricas, llamadas a LLM ni resultados de pruebas.
- **Separación estricta:** generación ≠ validación ≠ aprobación humana ≠ ejecución (`403` si no hay aprobación).
- **Datos sintéticos:** usar exclusivamente los datasets de `inputs/flowforge-examples/`; nunca subir secretos ni credenciales.
- **Idioma:** mantener toda la documentación `.md`, `inputs/` e interfaz en español.
- **Reglas corporativas SDD:** no modificar los archivos de `.agents/rules/`.
