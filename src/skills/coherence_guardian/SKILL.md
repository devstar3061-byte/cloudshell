# Skill: `coherence_guardian`

- **Identificador:** `coherence_guardian`
- **Versión:** `1.0.0`
- **Responsable:** Equipo Gobernanza FLOWFORGE
- **Estado de validación:** `aprobada`
- **Programación:** Semanal — todos los lunes a las 09:00 (`0 9 * * 1`, zona horaria `Europe/Madrid`)
- **Descripción:** Audita la coherencia de workflows y datos automatizados, repara automáticamente inconsistencias seguras y genera alertas solicitando confirmación humana cuando detecta casos ambiguos o de riesgo.

## Política de Acción
- **Reparación automática (confianza alta / determinista):**
  - Eliminación de espacios en blanco sobrantes en cabeceras o campos de texto.
  - Eliminación de filas 100% idénticas (duplicados exactos sin conflicto de valores).
  - Limpieza de conexiones huérfanas en workflows en estado borrador que apunten a nodos inexistentes.
- **Alerta y confirmación previa (confianza baja / riesgo de negocio):**
  - Duplicados de `record_id` con valores distintos en importe o estado (conflicto de datos).
  - Campos obligatorios vacíos (`responsable` nulo), importes negativos o estados fuera de catálogo.
  - Workflows que referencien skills inexistentes o no aprobadas.

## Contrato de entrada
- `workflows`: lista de workflows (nodos, conexiones, estado) a auditar.
- `dataset_paths`: lista de archivos Excel/CSV automatizados a comprobar.
- `approved_skills`: conjunto de identificadores de skills aprobadas.
- `apply_safe_fixes`: booleano (`True` por defecto) para aplicar correcciones seguras automáticamente.

## Contrato de salida
- `schedule`: expresión cron (`0 9 * * 1`) y zona horaria (`Europe/Madrid`).
- `auto_fixed`: lista de correcciones seguras aplicadas automáticamente.
- `alerts`: lista de alertas pendientes que requieren confirmación humana antes de actuar.
- `summary_markdown`: informe semanal en Markdown listo para auditoría.
