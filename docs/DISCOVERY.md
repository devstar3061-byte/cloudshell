# Documento de Discovery (`docs/DISCOVERY.md`)

> **Fuente principal:** `inputs/CHALLENGE_BRIEF.md` (requisitos de FLOWFORGE AI) y sesiones de alineación `/grill-me`.

## 1. Objetivo de Negocio
- **Dominio:** Plataforma transversal de automatización inteligente de procesos empresariales mediante agentes de IA (**FLOWFORGE AI**).
- **Usuarios principales:** Equipos de Operaciones, Finanzas, Ingeniería, Tecnología, RRHH y Administración de Telefónica.
- **Capacidades clave a demostrar en el Hackathon:**
  1. **Comprensión:** Interpretar una solicitud en lenguaje natural y archivos tabulares en requisitos estructurados Pydantic.
  2. **Colaboración:** 5 agentes especializados coordinados por `FlowForgeOrchestrator` diseñando, verificando y gobernando el workflow.
  3. **Ejecución real:** Procesar 3 Excels sintéticos, eliminar duplicados, detectar errores y descargar informes reales.
  4. **Reutilización:** Catálogo de skills versionadas (`src/skills/`) y memoria evolutiva (`knowledge/memory/`).

## 2. Materiales de Entrada Auditados (`inputs/`)
- **Brief de requisitos (`inputs/CHALLENGE_BRIEF.md`):** Alcance completo de FLOWFORGE AI, criterios de aceptación y seguridad.
- **Ejemplo 1 (`inputs/flowforge-examples/excel-consolidation/`):**
  - `operaciones_norte.xlsx` (3 filas: incluye `responsable` nulo y `importe_eur` negativo)
  - `operaciones_centro.xlsx` (3 filas: incluye duplicado `OP-1001` y `estado` inválido)
  - `operaciones_sur.xlsx` (2 filas: incluye duplicado `OP-1004`)
  - `reglas_validacion.md`: reglas explícitas de deduplicación y validación.
- **Ejemplo 2 (`inputs/flowforge-examples/csv-reporting/`):**
  - `incidencias_q4.csv` + `procedimiento_informe.md`.

## 3. Decisiones Arquitectónicas y Restricciones
- **Proyecto GCP y Región única:** `telefonica26mad-306` en `europe-west1` (`agent-config.json`).
- **Estructura del repositorio:** Adaptación de la plantilla SDD de 7 capas manteniendo `.agents/rules/` intactas, entregables en `src/`, documentación en `docs/` y conocimiento en `knowledge/`.
- **Transparencia en inferencia:** Mientras no haya ADC activo en este entorno de Cloud Shell, `DiscoveryAgent` opera en modo `determinista_local` y lo indica explícitamente sin simular llamadas a Vertex AI.
- **Persistencia MVP:** SQLite local (`src/backend/data/flowforge.db`), artefactos en disco y memoria en Markdown, con interfaces preparadas para migrar a Cloud SQL / Cloud Storage.

## 4. Decisiones Cerradas en `/grill-me`
1. **Ubicación:** Reutilizar la plantilla actual (`thelook-starter-kit`) conectada a `github.com/devstar3061-byte/cloudshell.git`, transformándola por completo para FLOWFORGE AI.
2. **Integración SDD:** Mantener el esquema de capas (`AGENTS.md`, `.agents/`, `inputs/`, `docs/`, `knowledge/`, `src/`, `infra/`) eliminando los contenidos de ejemplo de *TheLook*.
3. **GCP:** Configurar para `telefonica26mad-306` en `europe-west1`.
4. **Datos de prueba:** Generar datasets sintéticos propios en `inputs/flowforge-examples/` (sin datos corporativos).
5. **Idioma:** Toda la documentación `.md`, `inputs/`, interfaz y presentaciones en **español**.
