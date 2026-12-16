# Skill: `excel_processor`

- **Identificador:** `excel_processor`
- **Versión:** `1.0.0`
- **Responsable:** Equipo Core FLOWFORGE
- **Estado de validación:** `aprobada`
- **Descripción:** Lectura, consolidación, normalización de columnas, eliminación de duplicados por clave y exportación de archivos Excel (`.xlsx`, `.xls`) y CSV.

## Contrato de entrada
- `file_paths`: lista de rutas de archivos Excel/CSV validados.
- `dedup_key`: columna clave para detectar y eliminar duplicados (opcional, ej. `record_id`).
- `output_path`: ruta del archivo `.xlsx` consolidado de salida.

## Contrato de salida
- `total_rows_read`: total de filas leídas.
- `consolidated_rows`: filas tras deduplicación.
- `duplicates_removed`: lista de registros duplicados detectados (con archivo origen y clave).
- `columns`: lista de columnas normalizadas.
- `output_file`: ruta del Excel consolidado generado.
