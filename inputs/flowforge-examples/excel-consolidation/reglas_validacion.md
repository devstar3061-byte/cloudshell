# Reglas de Consolidación y Validación (Dataset Sintético)

## Objetivo
Combinar los archivos `operaciones_norte.xlsx`, `operaciones_centro.xlsx` y `operaciones_sur.xlsx` en un único Excel consolidado y generar un informe de errores.

## Reglas
1. **Deduplicación:** Eliminar registros duplicados utilizando la columna `record_id` (conservar el primer registro o el más reciente según `fecha_registro`).
2. **Campos obligatorios:** `record_id`, `departamento`, `responsable`, `importe_eur`, `estado`.
3. **Validación de tipos y rangos:**
   - `importe_eur` debe ser numérico y `>= 0`.
   - `estado` debe pertenecer a: `COMPLETADO`, `PENDIENTE`, `EN_PROGRESO`, `BLOQUEADO`.
4. **Salidas esperadas:**
   - Excel consolidado limpio (sin duplicados ni filas con errores críticos, o marcadas).
   - Informe de validación detallando fila, archivo origen, `record_id` y motivo del error o duplicado.
