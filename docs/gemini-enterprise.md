# Despliegue en Vertex AI Agent Engine y Registro en Gemini Enterprise

Los agentes de **FLOWFORGE AI** siguen el ciclo oficial de 3 capas de Google Cloud:

1. **Código (`Google ADK`):** `src/agents/adk_app.py` empaqueta `FlowForgeOrchestrator` y las herramientas deterministas (`listar_skills_disponibles`, `analizar_automatizacion`, `auditar_coherencia_semanal`) como un `LlmAgent`.
2. **Runtime (`Vertex AI Agent Engine`):** Ejecuta el código del agente en un entorno gestionado en GCP y genera un recurso `projects/telefonica26mad-306/locations/europe-west1/reasoningEngines/{ID}`.
3. **Portal Corporativo (`Gemini Enterprise`):** Registra el agente desplegado en Agent Engine para que cualquier empleado autorizado pueda descubrirlo e invocarlo desde la interfaz web de Gemini Enterprise con **OAuth delegado por usuario**.

## Paso 1: Preparar credenciales y APIs en GCP
```bash
gcloud auth login --update-adc
gcloud config set project telefonica26mad-306
gcloud services enable aiplatform.googleapis.com discoveryengine.googleapis.com cloudscheduler.googleapis.com
```

## Paso 2: Instalar Google ADK y desplegar en Agent Engine
```bash
cd src/backend
uv pip install --python .venv/bin/python google-adk google-cloud-aiplatform
```
A continuación, despliega `build_adk_agent()` desde `src/agents/adk_app.py` en **Vertex AI Agent Engine** (`region=europe-west1`, proyecto `telefonica26mad-306`) y anota el **Reasoning Engine Resource Path** devuelto:
```text
projects/telefonica26mad-306/locations/europe-west1/reasoningEngines/<ENGINE_ID>
```

## Paso 3: Registrar en Gemini Enterprise
1. Abre tu **Gemini Enterprise App** en Google Cloud Console (requiere rol `roles/discoveryengine.admin`).
2. Ve a **Agents → + Add agent → Custom agent via Agent Engine**.
3. Configura:
   - **Nombre:** `FLOWFORGE AI Orchestrator`
   - **Descripción:** *"Transforma procedimientos manuales y archivos Excel/CSV en automatizaciones validadas con 5 agentes, ejecuta auditorías semanales de coherencia y solicita aprobación humana antes de actuar."*
   - **Resource Path:** pega el `reasoningEngines/<ENGINE_ID>` del Paso 2.
   - **Authorization:** selecciona la autorización OAuth delegada (`flowforge-user-oauth`) definida en `agent-config.json`.
4. Guarda y verifica que aparece en la pestaña **Our agents** de Gemini Enterprise.

## Convivencia con la App React
- **Gemini Enterprise** actúa como entrada conversacional corporativa y descubrimiento centralizado.
- **Frontend React (`src/frontend/`)** aporta la experiencia visual avanzada: **Workflow Designer (React Flow)**, **Testing Lab**, **Execution Center** y panel de alertas de **Coherence Guardian**.
