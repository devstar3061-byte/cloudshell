# Workflow Validado: Consolidación y Validación v1

- **Identificador:** `consolidacion_validacion_v1`
- **Estado:** `aprobado`
- **Grafo de nodos:**
  1. `n1_input` — Ingesta de Archivos
  2. `n2_excel` — Consolidar y Deduplicar (`excel_processor`)
  3. `n3_validate` — Validar Reglas y Campos (`data_validator`)
  4. `n4_report` — Generar Informe de Errores (`report_generator`)
  5. `n5_approval` — Aprobación y Gobernanza (aprobación humana obligatoria)
- **Verificación:** Cubierto por `src/skills/workflow_executor/tests/test_workflow_executor.py` y `src/backend/tests/test_api_e2e.py`.
