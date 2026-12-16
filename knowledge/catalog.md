# FLOWFORGE AI — Catálogo de Conocimiento

Índice central de patrones reutilizables, workflows aprobados y memoria evolutiva de FLOWFORGE AI.

## Patrones (`knowledge/patterns/`)
- [consolidacion_excel.md](patterns/consolidacion_excel.md): Patrón estándar de consolidación, deduplicación y validación de archivos Excel/CSV.

## Workflows Validados (`knowledge/workflows/`)
- [consolidacion_validacion_v1.md](workflows/consolidacion_validacion_v1.md): Workflow de 5 nodos verificado con `pytest` sobre los datasets sintéticos de `inputs/flowforge-examples/`.

## Memoria Evolutiva (`knowledge/memory/`)
- Directorio donde `FlowForgeOrchestrator` escribe automáticamente fichas Markdown cada vez que una automatización supera las pruebas, recibe aprobación humana explícita y se ejecuta correctamente con `/run-workflow`.
