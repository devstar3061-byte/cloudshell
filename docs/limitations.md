# Limitaciones Conocidas (MVP)

1. **Inferencia LLM / Vertex AI:** En este entorno sin ADC activo ni cuenta `gcloud` seleccionada, `DiscoveryAgent` opera en modo `determinista_local` para no simular llamadas a Gemini. Al activar ADC en `telefonica26mad-306`, puede conectarse directamente a Vertex AI.
2. **Persistencia local:** El MVP utiliza SQLite y sistema de archivos local; para producción en Cloud Run debe migrarse a Cloud SQL y Cloud Storage.
3. **Generación de código nuevo:** Las skills nuevas propuestas no se ejecutan automáticamente sin revisión y aprobación previa.
