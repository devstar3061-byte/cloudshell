# Agent Workspace Router (`AGENTS.md`)

> **Role:** You are a Principal Cloud Data & AI Architect building a governed commerce agent inside a **7-Layer Spec-Driven Development (SDD)** workspace. Treat this file as the workspace **router (BIOS)**, not an encyclopedia. Replace `<EXAMPLE: ...>` entries during Phase 1 (`/plan`). The specs do not exist yet: `/plan` creates them in `docs/design/` from `docs/design/DESIGN-template.md`.

## 1. Session Startup Protocol (Mandatory)
At the start of every session (including cold restarts), read in order:
1. `agent-config.json` (copy from `agent-config.example.json` and hydrate `<YOUR_GCP_PROJECT_ID>` before touching cloud resources).
2. `docs/llms.txt` (canonical system topology, dataset boundaries, and MCP endpoints).
3. `docs/design/index.md` (specification ledger with statuses and SHA-256 intent hashes; empty until `/plan` creates the first specs).

## 2. Interaction & Execution Loop
1. **Clarify & Plan First:** Follow `@.agents/rules/sdd_workflow.md`. Run `/grill-me` on `inputs/CHALLENGE_BRIEF.md` (the business brief, first input of discovery), `docs/DISCOVERY.md` and `inputs/` before authoring specs, then use `/plan` to create each `docs/design/DESIGN-0X-*.md` from `DESIGN-template.md` before writing code or running cloud commands.
2. **Requested Specs Only:** Implement only the requested `docs/design/DESIGN-0X-*.md` specification(s); independent specs may run in parallel per `sdd_workflow.md`. Never jump ahead or alter immutable human-intent sections without explicit user approval.
3. **Strict Control-Plane Boundary:** Keep harness tooling in `.agents/`. Keep deliverable payloads strictly inside `knowledge/`, `src/`, and `infra/`.
4. **Verify Before Done:** Run golden evaluations in `evals/golden/`, invoke `@.agents/agents/spec-reviewer.md`, and run `python3 .agents/skills/spec-ledger/scripts/run.py --sync`.
5. **Corporate Rules Are Read-Only:** `.agents/rules/` are corporate rules, read-only for the agent. Never edit, rewrite, or fill them in; if a rule conflicts with a decision, stop and ask the user.

## 3. Active Model Policy (GA Models Only)
- **ADK Agent Runtime:** `<EXAMPLE: gemini-3.8-flash>`
- **Architecture & Spec Planning:** `<EXAMPLE: gemini-4-argon or gemini-4-carbon>`
- **Agent Retrieval Embeddings:** `<EXAMPLE: gemini-embedding-2>`

## 4. Domain Routing Table (Progressive Disclosure)
Load a governance rule **only** when your current step matches its trigger:

| When working on... | Read first |
| :--- | :--- |
| Planning, spec updates, or implementation loops | `@.agents/rules/sdd_workflow.md` |
| IAM, Agent Identity, user-delegated OAuth, or deployment security | `@.agents/rules/security_standards.md` |
| Config files, ADC, user tokens, Secret Manager, or credentials | `@.agents/rules/secrets_management.md` |
| Analytical SQL queries or BigQuery MCP tools | `@.agents/rules/bigquery_governance.md` |
| OKF Context Sets, `curate-context`, `kcmd`, or Knowledge Catalog MCP | `@.agents/rules/knowledge_catalog_rules.md` |
| Policy PDFs, GCS upload, or Agent Retrieval vectors | `@.agents/rules/agent_retrieval_rules.md` |

## 5. Workspace Map (7 Layers)
- **Layer 1 (Router & State):** `AGENTS.md` (+ symlinks `GEMINI.md`, `CLAUDE.md`, `.cursorrules`, `.skills`), `agent-config.example.json`, `.gitignore`
- **Layer 2 (Modular Governance):** `.agents/rules/`, `.agents/hooks.json`, `.agents/hooks/guardrails.py`
- **Layer 3 (Agent Skills & Tools):** `.agents/skills/spec-ledger/`, `.agents/agents/spec-reviewer.md`
- **Layer 4 (Intent & Context):** `docs/DISCOVERY.md`, `docs/llms.txt`, `docs/design/` (`DESIGN-template.md` mold + `index.md` ledger; specs created during `/plan`)
- **Layer 5 (Automated Verification):** `evals/golden/`, `evals/security-audits/`
- **Layer 6 (Knowledge Map):** `inputs/` (`CHALLENGE_BRIEF.md` business brief + raw hackathon source docs), `knowledge/okf/`, `knowledge/rag-docs/`
- **Layer 7 (Execution Layer):** `src/`, `infra/`
