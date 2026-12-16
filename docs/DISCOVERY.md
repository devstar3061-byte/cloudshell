# Phase 1 Discovery Brief (`docs/DISCOVERY.md`)

> **Start here:** discovery starts from `inputs/CHALLENGE_BRIEF.md`, the business brief written by the business owner. Its questions and success criteria drive every decision below. Teams with their own use case replace that file (and the rest of `inputs/`) with their own.
>
> **Instructions:** Run `/grill-me` with Antigravity on `inputs/CHALLENGE_BRIEF.md`, this file and the raw materials in `inputs/` to lock down all requirements before drafting `docs/llms.txt` and creating the specs (4 or 5, `DESIGN-01` to `DESIGN-0N`, per the spec map decided in `/grill-me`) from `docs/design/DESIGN-template.md`. `/plan` replaces every `<EXAMPLE: ...>` marker below.

## 1. Business Objective
- **Target Domain:** `<EXAMPLE: one-line description of the agent, derived from the Context section of CHALLENGE_BRIEF.md>`
- **Primary End Users:** `<EXAMPLE: who uses the agent, from CHALLENGE_BRIEF.md>`
- **Core Questions the Agent Must Answer:**
  1. `<EXAMPLE: brief question 1 restated with the certified definition, filter and time window that answer it>`
  2. `<EXAMPLE: brief question 2 restated with the policy document that answers it>`
  3. `<EXAMPLE: brief question 3 restated with the data and the policy needed together>`
  4. `<EXAMPLE: brief question 4 (what the agent must refuse) restated as testable guardrails>`

## 2. Source Materials Audited (`inputs/`)
- **Business Brief (`inputs/CHALLENGE_BRIEF.md`):** `<EXAMPLE: questions, success criteria, constraints and out-of-scope items confirmed with the business owner>`
- **Structured Analytical Data:** `<EXAMPLE: dataset and exact tables verified with read-only queries>`
- **Business Context Documents (`inputs/okf-business-context/`):** `<EXAMPLE: KPI definitions and join pitfalls found>`
- **Unstructured Policy PDFs (`inputs/rag-policies/`):** `<EXAMPLE: PDF filenames, how each is structured and which ones answer which brief question>`

## 3. Architectural Decisions & Constraints
- **Target Single Region:** `<EXAMPLE: one region for every resource>`
- **New Knowledge Catalog Context Set ID:** `<EXAMPLE: new context set id>`
- **Protected Entry Groups (Do NOT Modify):** `<EXAMPLE: existing shared context sets in project>`
- **Agent Retrieval Collection ID & GCS Bucket:** `<EXAMPLE: collection id / gs://<PROJECT_ID>-...>`
- **ADK Agent Name & Model:** `<EXAMPLE: agent name on an active GA model>`

## 4. Open Questions Resolved via `/grill-me`
- [ ] Confirmed reporting window and time zone (`<EXAMPLE: from the Constraints section of CHALLENGE_BRIEF.md>`).
- [ ] Confirmed separation between Knowledge Catalog (definitions, formulas, joins) and Agent Retrieval (policy clauses and pages).
- [ ] Confirmed read-only data access and zero hardcoded project IDs or secrets.

## 5. Decisiones del grill-me
> `/grill-me` (Prompt 1A) writes its decision table here: one row per decision, each traced to a question or success criterion in `inputs/CHALLENGE_BRIEF.md`.

- `<EXAMPLE: Decision 1: ... (brief question or criterion it serves)>`
