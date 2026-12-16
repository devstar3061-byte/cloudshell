# Biblioteca de Skills (`src/skills/`)

Cada skill es un módulo determinista e independiente con `SKILL.md`, `scripts/` y `tests/`:

- `excel_processor`: Lectura, normalización, consolidación y deduplicación por clave (`record_id`) con exportación a `.xlsx`.
- `data_validator`: Validación de campos obligatorios, mínimos numéricos y listas de valores permitidos.
- `report_generator`: Generación de informes en Markdown (`.md`) y libros Excel de incidencias/duplicados (`.xlsx`).
- `workflow_executor`: Ejecución topológica controlada exclusivamente de skills preaprobadas.
- `skill_discovery`: Descubrimiento y puntuación de skills reutilizables a partir de `SKILL.md`.
- `coherence_guardian`: Auditoría semanal de coherencia de workflows y datos automatizados (Lunes 09:00 `0 9 * * 1`, `Europe/Madrid`); repara automáticamente incidencias deterministas seguras y genera alertas de confirmación humana cuando existe incertidumbre o riesgo de negocio.
