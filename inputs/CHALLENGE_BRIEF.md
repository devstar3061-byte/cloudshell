# Brief de Requisitos: FLOWFORGE AI

> **Proyecto:** FLOWFORGE AI — Plataforma Empresarial de Generación Inteligente de Automatizaciones mediante Agentes de IA
> **Ámbito:** Hackathon Google Cloud · Producto transversal para Telefónica (Operaciones, Ingeniería, Tecnología, Finanzas, RRHH, Administración)

## 1. Contexto y Problema
En organizaciones grandes como Telefónica existen múltiples procesos repetitivos que combinan documentos, hojas de cálculo Excel/CSV, reglas de validación e informes periódicos. Automatizarlos requiere esfuerzo técnico, pruebas y mantenimiento, y con frecuencia distintos equipos crean soluciones aisladas sin reutilizar lo que ya existe.

**Objetivo:** Reducir la distancia entre describir un procedimiento manual en lenguaje natural y disponer de una automatización ejecutable, probada, gobernada y reutilizable.

## 2. Usuarios Objetivo
- **Operaciones e Ingeniería:** consolidación y validación de registros operativos.
- **Finanzas y Administración:** control de importes, estados y detección de inconsistencias.
- **RRHH y Gestión Documental:** generación de informes periódicos a partir de hojas de cálculo o CSV.

## 3. Requisitos Funcionales
1. **Entrada en lenguaje natural y archivos:** El usuario describe el proceso y adjunta archivos (`.xlsx`, `.xls`, `.csv`, `.md`, `.txt`, `.json`) o selecciona un ejemplo sintético.
2. **Arquitectura Multiagente (5 agentes + Orquestador):**
   - `Discovery Agent`: interpreta solicitud y archivos en un contrato JSON validado con Pydantic (`objetivo`, `entradas`, `operaciones`, `reglas`, `salidas`, `restricciones`, `informacion_pendiente`).
   - `Architect Agent`: diseña un workflow estructurado (nodos, conexiones y dependencias) representable en React Flow.
   - `Developer Agent`: busca y reutiliza skills preaprobadas en `src/skills/` y consulta `knowledge/memory/`.
   - `Testing Agent`: ejecuta pruebas reales (`pytest`) y registra resultado, duración y evidencia.
   - `Governance Agent`: valida seguridad, extensiones, límites, permisos y exige aprobación humana explícita.
   - `FlowForgeOrchestrator`: coordina `/teamwork` y `/run-workflow` con trazabilidad real de eventos.
3. **Biblioteca de Skills deterministas (`src/skills/`):**
   - `excel_processor`, `data_validator`, `report_generator`, `workflow_executor`, `skill_discovery`.
   - Los cálculos y validaciones se ejecutan en Python determinista, no mediante alucinaciones de un LLM.
4. **Interfaz Web (7 pantallas en español):**
   - `Dashboard`, `Automation Builder`, `Agent Workspace`, `Workflow Designer` (React Flow), `Testing Lab`, `Execution Center` y `Skills Library`.
5. **Caso de Uso Obligatorio MVP — Consolidación inteligente de datos:**
   - Entrada: 3 archivos Excel (`operaciones_norte.xlsx`, `operaciones_centro.xlsx`, `operaciones_sur.xlsx`) + instrucción en lenguaje natural.
   - Operaciones: consolidar, eliminar duplicados por `record_id`, validar campos obligatorios, rangos (`importe_eur >= 0`) y valores permitidos (`estado`).
   - Salidas descargables: Excel consolidado (`.xlsx`), informe de validación (`.md`) y libro Excel de errores/duplicados (`.xlsx`).
6. **Memoria Evolutiva (`knowledge/memory/`):**
   - Solo tras superar pruebas y aprobación explícita, guardar ficha Markdown con solución, skills y resultados para reutilización futura.

## 4. Requisitos No Funcionales y Restricciones de Seguridad
- **Prohibido simular resultados:** sin métricas inventadas, sin botones falsos, sin afirmar pruebas superadas sin ejecución real.
- **Separación estricta:** generación ≠ validación ≠ aprobación ≠ ejecución. Ningún agente puede aprobar ni ejecutar automáticamente código arbitrario.
- **Validación de archivos:** límite de 10 MB, lista blanca de extensiones y prevención de *path traversal*.
- **Sin secretos en el repositorio:** `agent-config.json` excluido en `.gitignore`; uso exclusivo de datasets sintéticos en pruebas.

## 5. Criterios de Aceptación del MVP
- [x] Backend FastAPI + SQLite operativo y verificado (`/api/health` y API completa).
- [x] Frontend React + TypeScript + Vite + React Flow compilando y conectado al backend.
- [x] 5 skills deterministas implementadas y validadas con `pytest`.
- [x] Orquestación `/teamwork` de los 5 agentes con registro real de eventos en SQLite.
- [x] Bloqueo verificado (HTTP 403) si se intenta ejecutar sin aprobación explícita.
- [x] Ejecución `/run-workflow` generando artefactos descargables reales y memoria evolutiva.
- [x] Documentación técnica en español (`docs/*.md`) + demo interactiva y presentación HTML.
- [ ] *(Siguiente fase GCP)* Activación de ADC en `telefonica26mad-306` (`europe-west1`) para Vertex AI / Gemini + despliegue en Cloud Run.
