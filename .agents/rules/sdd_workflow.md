# Rule: Spec-Driven Development (SDD) Workflow & Active Models

- **MUST** respect each spec's `depends_on` frontmatter: start a spec only after every spec it depends on has met its acceptance criteria.
- **MAY** run specs with no mutual dependency in parallel (for example `DESIGN-01` and `DESIGN-02` with `/swarm`), as long as each one edits only its own `target_files` and no shared file is written concurrently. Specs with a dependency chain (`DESIGN-03` -> `DESIGN-04` -> `DESIGN-05`) run in order.
- **MUST** create every new spec by copying `docs/design/DESIGN-template.md` (keep its frontmatter fields and section headings) and seal it with `python3 .agents/skills/spec-ledger/scripts/run.py --sync`.
- **MUST** treat everything above `## Implementation Notes & Design Deltas` in `docs/design/DESIGN-*.md` as immutable human intent. Record implementation adaptations via `python3 .agents/skills/spec-ledger/scripts/run.py --append-delta <spec> --note "..."`.
- **MUST** close every spec with `spec-ledger --append-delta` followed by `python3 .agents/skills/spec-ledger/scripts/run.py --check` (`0 drift`), and run `--check` once more after parallel specs are merged.
- **MUST** write the golden questions with expected values in `evals/golden/eval_questions.json` before implementing the agent spec. Compute expected values directly in BigQuery with the `knowledge/okf/` formulas and take exact clauses (document, Clause ID, page) from the policy PDFs; **NEVER** use an agent answer as an expected value.
- **MUST** keep evaluation scripts in `evals/golden/` (never in tool scratch or temporary directories) so every result is reproducible.
- **MUST** use strictly active GA models across code, configs, and prompts:
  - ADK Agent Runtime: **`gemini-3.8-flash`**
  - Architecture & Spec Planning: **`gemini-4-argon`**, **`gemini-4-carbon`**, or **`gemini-4-hydrogen`**
  - Agent Retrieval Embeddings: **`gemini-embedding-2`**
- **MUST** call `gemini-3.x` models (such as `gemini-3.8-flash`) through the Vertex AI `global` model endpoint: set the model location to `global` (for example `GOOGLE_CLOUD_LOCATION=global`), while data services (Knowledge Catalog, Agent Retrieval, Cloud Storage, Agent Runtime) stay in the region configured in `agent-config.json`.
- **MUST** invoke `@.agents/agents/spec-reviewer.md` in a clean context window after implementing `src/` or `infra/`.
