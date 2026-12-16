# Sistema Multiagente

FLOWFORGE AI coordina cinco agentes especializados mediante `FlowForgeOrchestrator` (`src/agents/orchestrator.py`):

1. **Discovery Agent:** Interpreta la solicitud en lenguaje natural y los archivos adjuntos, generando un objeto `DiscoveryResult` validado con Pydantic.
2. **Architect Agent:** Diseña el grafo de workflow (`WorkflowPlan`) compatible con React Flow, marcando nodos de aprobación humana.
3. **Developer Agent:** Busca y prioriza skills preaprobadas en `src/skills/` mediante `skill_discovery` y consulta `knowledge/memory/`.
4. **Testing Agent:** Ejecuta `pytest` real sobre `src/skills/` y registra evidencias, duración y estado.
5. **Governance Agent:** Verifica extensiones, tamaños, ausencia de skills no aprobadas y bloquea cualquier ejecución sin aprobación explícita.

## Patrones implementados
- `/teamwork`: Colaboración secuencial coordinada entre los 5 agentes.
- `/run-workflow`: Ejecución controlada de skills aprobadas con registro de memoria evolutiva.
