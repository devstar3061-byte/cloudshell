# Skill: `report_generator`

- **Identificador:** `report_generator`
- **Versión:** `1.0.0`
- **Responsable:** Equipo Core FLOWFORGE
- **Estado de validación:** `aprobada`
- **Descripción:** Generación de informes de validación y resúmenes ejecutivos en Markdown y Excel a partir de resultados reales de procesamiento.

## Contrato de entrada
- `consolidation_result`: salida de `excel_processor`.
- `validation_result`: salida de `data_validator`.
- `output_dir`: directorio donde guardar el informe Markdown y/o Excel de errores.

## Contrato de salida
- `summary_markdown`: informe en texto Markdown.
- `report_md_path`: ruta del archivo `.md` generado.
- `report_xlsx_path`: ruta del archivo `.xlsx` de errores generado (si hay errores o duplicados).
