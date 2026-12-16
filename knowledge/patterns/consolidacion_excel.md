# Patrón: Consolidación y Validación de Archivos Excel

- **Identificador:** `patron-consolidacion-excel`
- **Versión:** `1.0.0`
- **Skills involucradas:** `excel_processor` → `data_validator` → `report_generator`
- **Aplicabilidad:** Operaciones, Finanzas, RRHH, Administración y cualquier área que combine múltiples hojas de cálculo periódicas.

## Flujo Recomendado
1. Validar extensiones (`.xlsx`, `.xls`, `.csv`) y tamaño máximo (10 MB).
2. Normalizar cabeceras y concatenar registros conservando trazabilidad de archivo origen.
3. Deduplicar por clave única configurable (`record_id` u otra columna definida en reglas).
4. Validar campos obligatorios, mínimos numéricos y valores permitidos.
5. Exportar Excel consolidado e informe de incidencias/duplicados tras aprobación humana.
