# Hackathon Starter Template: 7-Layer SDD Agentic Workspace

Welcome to the **2-3 Hour Spec-Driven Development (SDD) Hackathon Starter Kit**.

This workspace provides the complete 7-layer scaffolding, deterministic PreToolUse guardrails, `spec-ledger` drift tracker, and raw business inputs inside `inputs/`. Every template file contains guided `<EXAMPLE: ...>` placeholders so you can drive discovery, specification, implementation, and verification with **Google Antigravity**.

## Quick Start (4 Phases)

1. **Hydrate Configuration (Phase 0):**
   - Authenticate locally: `gcloud auth login --update-adc`
   - Copy `agent-config.example.json` to `agent-config.json` (gitignored) and replace `<YOUR_GCP_PROJECT_ID>` plus `<EXAMPLE: ...>` resource names.
2. **Discover & Specify (Phase 1):**
   - Read the business brief `inputs/CHALLENGE_BRIEF.md` first: it is the starting point of discovery. Teams with their own use case replace it with their own brief and their own `inputs/`.
   - Inspect the raw business documents in `inputs/okf-business-context/` and `inputs/rag-policies/`.
   - Fill out `docs/DISCOVERY.md` with Antigravity (`/grill-me`), then refine `docs/llms.txt` and create the specs (4 or 5, `DESIGN-01` to `DESIGN-0N`, as decided in `/grill-me`) from `docs/design/DESIGN-template.md` (`/plan`). `docs/design/` ships with only the mold and an empty `index.md`.
   - Lock your intent hashes: `python3 .agents/skills/spec-ledger/scripts/run.py --sync` (before `/plan` it reports `0 spec(s)`).
3. **Stage Knowledge & Build Agent (Phases 2-3):**
   - Stage OKF files into `knowledge/okf/bundle/` and publish to Knowledge Catalog with the dak `curate-context` skill (`DESIGN-01`).
   - Stage policy PDFs into `knowledge/rag-docs/` and index into Agent Retrieval (`DESIGN-02`).
   - Scaffold and implement the Python ADK agent in `src/` (`DESIGN-03`).
4. **Verify & Deploy (Phase 4):**
   - Author `evals/golden/eval_questions.json` from `eval_questions.example.json`, test locally via `agents-cli playground` / `adk web`, run `spec-reviewer`, and deploy to Agent Runtime (`DESIGN-04`).

## Included Source Materials (`inputs/`)
- `inputs/CHALLENGE_BRIEF.md`: the business owner's brief (questions, success criteria, constraints, out of scope). First input of discovery.
- `inputs/okf-business-context/`: 2 business context Markdown files defining analytical KPIs, join paths, and pitfalls.
- `inputs/rag-policies/`: 3 two-page policy PDFs covering returns, distribution center SLAs, and VIP discount governance.
