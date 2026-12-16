# Rule: Agent Retrieval & Verbatim Policy Citation Standards

- **MUST** keep all narrative policy PDFs strictly in **Agent Retrieval** (`vectorsearch.googleapis.com/v1`, collection `thelook-hackathon-policies`, region `us-central1`) backed by GCS bucket `gs://<YOUR_GCP_PROJECT_ID>-thelook-hackathon-rag` (`us-central1`).
- **NEVER** embed full policy PDF texts inside Knowledge Catalog OKF files.
- **MUST** generate chunk embeddings using active GA model **`gemini-embedding-2`** and enable hybrid (semantic + lexical) retrieval.
- **MUST** index every clause chunk with structured citation metadata: `doc_title`, `doc_filename`, `doc_id`, `section`, `clause_id`, `page_number`, and `gcs_uri`.
- **MUST** request the citation metadata explicitly with `outputFields` in every `batchSearch` or search call; metadata fields are not returned by default.
- **MUST** return a **verbatim excerpt, document filename, exact Clause ID (e.g., `Clause 3.2`), and exact page number (e.g., `Page 2`)** in every response referencing a policy rule, SLA limit, discount cap, or margin floor.
