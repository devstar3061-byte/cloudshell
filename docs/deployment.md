# Despliegue y Ejecución Local

## Requisitos
- Python 3.12+ (`uv` recomendado)
- Node.js 20+ y `npm`
- Proyecto GCP: `telefonica26mad-306` (`europe-west1`)

## Ejecución local
1. **Backend:**
   ```bash
   cd src/backend
   PYTHONPATH=../.. .venv/bin/uvicorn app.main:app --reload --port 8000
   ```
2. **Frontend:**
   ```bash
   cd src/frontend
   npm run dev
   ```
3. **Pruebas:**
   ```bash
   PYTHONPATH=.:src/backend src/backend/.venv/bin/pytest src/backend/tests src/skills -v
   ```

## Despliegue en Google Cloud Run (siguiente paso)
- Contenerizar `src/backend` y `src/frontend` (o servir `dist/` desde FastAPI).
- Configurar Cloud Storage para artefactos persistentes y Vertex AI (`gcloud auth application-default login` / Service Account con `roles/aiplatform.user`).
