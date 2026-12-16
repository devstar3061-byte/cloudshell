# Seguridad y Gobernanza

- **Separación de responsabilidades:** Ningún agente puede aprobar ni ejecutar automáticamente código arbitrario.
- **Validación de subidas (`POST /api/upload`):** Restricción estricta de extensiones (`.xlsx`, `.xls`, `.csv`, `.md`, `.txt`, `.json`), límite de 10 MB y prevención de *path traversal* mediante resolución de rutas.
- **Ejecución controlada:** `workflow_executor` rechaza cualquier ejecución si `approved=False` o si una skill no pertenece a `APPROVED_SKILLS`.
- **Descarga segura (`GET /api/artifacts/{id}/{filename}`):** Validación estricta de ruta dentro de `artifacts/`.
- **Credenciales:** `agent-config.json` está excluido en `.gitignore`; no existen claves ni tokens en el código fuente.
