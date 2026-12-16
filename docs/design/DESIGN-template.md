---
spec_id: "DESIGN-XX"
title: "<Short Feature Title>"
status: "draft"
depends_on: "none"
target_files: "<comma-separated paths under knowledge/, src/, infra/, or evals/>"
spec_sha256: ""
updated_at: "YYYY-MM-DD"
---

# DESIGN-XX: <Short Feature Title>

<!--
How to use this mold:
1. Copy this file to docs/design/DESIGN-0N-<kebab-slug>.md (for example DESIGN-01-knowledge-catalog.md).
2. Set spec_id to DESIGN-0N, depends_on to "none" or a comma-separated list of spec IDs (for example "DESIGN-01, DESIGN-02"),
   status to draft | in_progress | implemented, and target_files to the only paths this spec may edit.
3. Fill sections 1-4 (immutable human intent once sealed). Leave spec_sha256 empty: spec-ledger --sync fills it.
4. Run: python3 .agents/skills/spec-ledger/scripts/run.py --sync && python3 .agents/skills/spec-ledger/scripts/run.py --check
5. During implementation, record adaptations only with spec-ledger --append-delta (never edit sections 1-4).
-->

## 1. Objective & Scope
State **what** must be achieved and **why** (declarative intent; avoid boilerplate code).
- In scope: `<capabilities this spec delivers>`
- Out of scope: `<what belongs to other specs>`

## 2. Inputs & Preconditions
- Config keys read from `agent-config.json`: `<list keys>`
- Upstream artifacts or dependencies: `<list upstream files or specs (must match depends_on)>`
- Governing rules: `<list the .agents/rules/*.md files this spec must comply with>`

## 3. Architectural Contract
- Target components, APIs, or MCP servers: `<list endpoints and resource IDs (read from agent-config.json, never hardcoded)>`
- Data/metadata schema or interface contracts: `<define exact fields and invariants>`
- Identity and credentials: `<which identity calls each API (end-user delegated token, local ADC, or Agent Identity)>`
- Explicit non-goals and protected resources: `<list protected assets>`

## 4. Acceptance Criteria (Definition of Done)
- [ ] `<Measurable verification check 1 (command + expected output)>`
- [ ] `<Measurable verification check 2>`
- [ ] `python3 .agents/skills/spec-ledger/scripts/run.py --check` exits `0` (`0 drift`) after the closing `--append-delta`.

## Implementation Notes & Design Deltas

*(Do not edit the human-intent sections above during implementation. Append actual decisions, IAM workarounds, and verification metrics below via `spec-ledger --append-delta`.)*
