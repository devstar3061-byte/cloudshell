# Agent Retrieval Policy PDF Staging Directory (`knowledge/rag-docs/`)

During **Phase 2 (`DESIGN-02`)**, copy the 3 verified policy PDFs from `inputs/rag-policies/` into this directory, upload them to your regional `us-central1` GCS bucket, and index clause-level chunks into **Agent Retrieval** (`vectorsearch.googleapis.com/v1`) using **`gemini-embedding-2`**.

Every indexed chunk MUST retain `doc_title`, `doc_id`, `section`, `clause_id`, `page_number`, and `gcs_uri` metadata so the ADK agent can return verbatim citations.
